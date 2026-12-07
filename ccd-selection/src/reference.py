"""Decode only a whitelist of exact WXF time expressions, with rational enclosures."""
from pathlib import Path
from functools import lru_cache
from fractions import Fraction
import csv,re
import sympy as sy
from wolframclient.deserializers import binary_deserialize
from wolframclient.language.expression import WLFunction
R=Path(__file__).resolve().parent/'results'
x=sy.Symbol('x')
def expr(e):
    if isinstance(e,int): return sy.Integer(e)
    h=str(e.head)
    if h=='Slot' and tuple(e.args)==(1,):return x
    ops={'Plus':sy.Add,'Times':sy.Mul,'Power':sy.Pow,'Rational':sy.Rational}
    return ops[h](*(expr(a) for a in e.args))
@lru_cache(maxsize=8000)
def isolations(poly):
    return sy.polys.polytools.intervals(poly,eps=sy.Rational(1,10**19))
def radical(e):
    # Rational interval arithmetic for simple radicals in quadratic outputs.
    from math import isqrt
    if isinstance(e,int):
        a=sy.Integer(e);return a,a
    h=str(e.head)
    if h=='Rational':
        a=expr(e);return a,a
    if h=='Power':
        a,b=radical(e[0]); power=expr(e[1])
        if power==sy.Rational(1,2) and a==b and a>=0:
            scale=10**35
            k=isqrt(int(a.p)*scale**2//int(a.q))
            return sy.Rational(k,scale),sy.Rational(k+1,scale)
        if power==-1 and a*b>0:return 1/b,1/a
        if power==2:
            return (0 if a<=0<=b else min(a*a,b*b),max(a*a,b*b))
        raise ValueError('unsupported radical power')
    if h=='Plus':
        parts=[radical(v) for v in e.args]
        return sum(v[0] for v in parts),sum(v[1] for v in parts)
    if h=='Times':
        a=b=sy.Integer(1)
        for v in e.args:
            c,d=radical(v);z=[a*c,a*d,b*c,b*d];a,b=min(z),max(z)
        return a,b
    raise ValueError('unsupported WXF time head '+h)
def enclosure(e):
    if isinstance(e,int) or str(e.head)!='Root':
        return radical(e)
    fn,rank,*other=e.args
    assert str(fn.head)=='Function' and (not other or other==[0])
    poly=sy.Poly(expr(fn[0]),x);real=[]
    for bounds,mult in isolations(poly): real.extend([bounds]*mult)
    assert 1<=rank<=len(real)
    return real[rank-1]

def main():
    with open('results/references.csv','w') as f:
        w=csv.writer(f);w.writerow(['id','roots','lower','upper','status'])
        for p in sorted(Path('inputs/roots').glob('*.wxf')):
            try:
                roots=binary_deserialize(p.read_bytes());brackets=[]
                for solution in roots:
                    t,=[entry[1] for entry in solution if str(entry.head)=='Rule' and entry[0]=='t']
                    brackets.append(enclosure(t))
                a=min(z[0] for z in brackets);b=min(z[1] for z in brackets)
                assert 0<=a<=b<=1
                w.writerow([p.stem,len(roots),a,b,'ok'])
            except Exception as e:w.writerow([p.stem,0,'','',type(e).__name__+' '+str(e)[:100]])
if __name__=='__main__':main()
