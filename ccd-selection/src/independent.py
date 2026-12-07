"""Independent exact coplanarity and barycentric checks. Unresolved cases stay unresolved."""
from pathlib import Path
import csv,random,struct
import sympy as s
import pandas as pd
from timing import preflight
t=s.Symbol('t')
def poly(p):return s.Poly(p,t,domain=s.QQ)
def interval_sign(p,lo,hi):
    a=b=0
    for c in p.all_coeffs():
        v=[a*lo,a*hi,b*lo,b*hi];a,b=min(v)+c,max(v)+c
    if a>0:return 1
    if b<0:return -1
    if a==b==0:return 0
    return None
def check(raw,typ):
    pts=[s.Matrix([s.Rational(v) for v in raw[k:k+3]]) for k in range(0,24,3)]
    q=[pts[k]+t*(pts[k+4]-pts[k]) for k in range(4)]
    if typ=='ee':
        a,b,c,d=q;e=b-a;f=d-c;w=c-a
    else:
        p,a,b,c=q;e=b-a;f=c-a;w=p-a
    n=e.cross(f);den=poly(n.dot(n));g=poly(n.dot(w))
    u=poly(w.cross(f).dot(n));v=poly((w.cross(e) if typ=='ee' else e.cross(w)).dot(n))
    tests=[den,u,v,den-u,den-v] if typ=='ee' else [den,u,v,den-u-v]
    if g.eval(0)==0 and den.eval(0)>0 and all(p.eval(0)>=0 for p in tests[1:]):return 'hit',0,0
    if g.is_zero:return 'coplanar interval unresolved','',''
    gcd=[s.gcd(g,p) for p in tests]
    for (l,h),mul in g.intervals(inf=0,sup=1,eps=s.Rational(1,10**80)):
        signs=[0 if p.is_zero or (z.degree()>0 and z.count_roots(l,h)>0) else interval_sign(p,l,h) for p,z in zip(tests,gcd)]
        if None in signs or signs[0]==0:return 'degenerate/uncertain root','',''
        if min(signs)>=0:return 'hit',l,h
    return 'miss','',''
def main():
    q=pd.read_csv('inputs/queries.csv').set_index('id')
    a,b=[preflight(m) for m in (0,1)]
    ids=set(q.index[(q.collection!='scalable')&(q.truth==1)])|set(a.index[(a.status!='ok')|(b.status!='ok')])
    rng=random.Random(7719)
    for (scene,typ),part in q.groupby(['scene','type']):
        ids.update(rng.sample(list(part.index),min(3,len(part))))
    raw=Path('inputs/xyz.bin').read_bytes()
    with open('results/independent.csv','w') as f:
        w=csv.writer(f);w.writerow(['id','type','truth','exact_status','lower','upper'])
        for i in sorted(ids):
            r=q.loc[i];status,lo,hi=check(struct.unpack_from('<24d',raw,192*i),r.type)
            w.writerow([i,r.type,r.truth,status,lo,hi])
if __name__=='__main__':main()
