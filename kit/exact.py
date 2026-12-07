"""Independent rational VF spot checks and the two documented EE pilot queries."""
from pathlib import Path
from fractions import Fraction
import csv,json,re,random,struct
import sympy as S
K=Path(__file__).resolve().parent;R=K/'results'; x=S.Symbol('t')
def verify_ee():
    readme=Path('Sample-Scalable-CCD-Data/README.md').read_text()
    block=readme.split('queries/3ee.csv\x60 contains the following:')[1].split('\x60\x60\x60cs')[1].split('\x60\x60\x60')[0]
    a=[list(map(int,row.split(','))) for row in block.strip().splitlines()]
    archive=Path('derived/pilot_3ee.csv')
    if archive.exists():
        assert a==[list(map(int,row.split(','))) for row in archive.read_text().splitlines()]
        assert json.loads(Path('derived/pilot_3ee.json').read_text())==[False,False]
    q=[S.Matrix([S.Rational(r[i],r[i+1]) for i in (0,2,4)]) for r in a]
    out=[]
    for j in range(2):
        v=q[8*j:8*j+8];a,b,c,d=[v[k]+x*(v[k+4]-v[k]) for k in range(4)]
        p=S.Poly((b-a).dot((c-a).cross(d-a)),x)
        real=[(lo+hi)/2 for (lo,hi),mult in p.intervals(eps=S.Rational(1,10**20))]
        nearest=min(real,key=lambda t:min(abs(t),abs(t-1)))
        out.append(dict(query=j,roots_closed=int(p.count_roots(0,1)),nearest=float(nearest),coeff=list(map(str,p.all_coeffs()))))
    (R/'pilot_ee.json').write_text(json.dumps(out,indent=2))

def poly(v):return S.Poly(v,x,domain=S.QQ)
def interval_sign(p,lo,hi):
    # Interval Horner evaluation; retries with tighter root enclosure if necessary.
    a=b=0
    for c in p.all_coeffs():
        z=[a*lo,a*hi,b*lo,b*hi];a,b=min(z)+c,max(z)+c
    if a>0:return 1
    if b<0:return -1
    if a==b==0:return 0
    return None
def check(q):
    p,a,b,c=[S.Matrix(q[3*i:3*i+3])+x*(S.Matrix(q[12+3*i:15+3*i])-S.Matrix(q[3*i:3*i+3])) for i in range(4)]
    e=b-a;f=c-a;d=p-a;n=e.cross(f)
    g=poly(n.dot(d))
    if g.is_zero:return 'coplanar',None
    den=poly(n.dot(n)); u=poly(d.cross(f).dot(n));v=poly(e.cross(d).dot(n))
    tests=[den,u,v,den-u-v];zeros=[S.gcd(g,h) for h in tests]
    ambiguous=False
    for (lo,hi),mult in g.intervals(eps=S.Rational(1,10**32),inf=0,sup=1):
        signs=[0 if z.degree()>0 and z.count_roots(lo,hi)>0 else interval_sign(h,lo,hi) for h,z in zip(tests,zeros)]
        if None in signs or signs[0]==0:ambiguous=True;continue
        if all(z>=0 for z in signs):
            if ambiguous:return 'earlier unresolved',None
            return 'true',(lo,hi)
    return ('unresolved' if ambiguous else 'false'),None
def main():
    verify_ee()
    rows=list(csv.DictReader((R/'queries.csv').open()));raw=Path('derived/coords.bin').read_bytes()
    selected=json.loads(Path('derived/exact.json').read_text())
    rng=random.Random(20261203)
    with (R/'exact_spot.csv').open('w') as out:
        w=csv.writer(out);w.writerow(['id','published','check','lo','hi'])
        for scene in sorted({r['scene'] for r in rows if r['group']=='main'}):
            for label in ['0','1']:
                ids=[i for i,r in enumerate(rows) if r['scene']==scene and r['group']=='main' and r['label']==label]
                for i in rng.sample(ids,min(len(ids),12)):
                    row=rows[i]
                    if row['id'] in selected:q=list(map(S.Rational,selected[row['id']]))
                    else:
                        assert row['rounded']=='0'
                        q=[S.Rational(z) for z in struct.unpack_from('<24d',raw,i*192)]
                    status,br=check(q);w.writerow([row['id'],label,status,*(br or ('',''))])
if __name__=='__main__':main()
