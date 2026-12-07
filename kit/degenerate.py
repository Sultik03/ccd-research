"""Exact fallback for unusable WXF time expressions and coplanar spot checks."""
import sympy as S
import csv,json
from pathlib import Path
from exact import interval_sign,poly,x
K=Path(__file__).resolve().parent;R=K/'results'
def earliest(q):
    p,a,b,c=[S.Matrix(q[3*i:3*i+3])+x*(S.Matrix(q[12+3*i:15+3*i])-S.Matrix(q[3*i:3*i+3])) for i in range(4)]
    n=(b-a).cross(c-a);den=poly(n.dot(n));g=poly(n.dot(p-a))
    u=poly((p-a).cross(c-a).dot(n));v=poly((b-a).cross(p-a).dot(n))
    terms=[den,g,u,v,den-u-v]
    for i,j in ((a,b),(b,c),(c,a)):
        cross=(p-i).cross(j-i);terms += [poly(cross.dot(cross)),poly((p-i).dot(p-j))]
    # A first contact is at 0, at 1, or on a polynomial sign boundary.
    # Factor and deduplicate all defining univariate polynomials.
    polys={poly(x),poly(x-1)}
    for h in terms:
        if h.degree()>0:polys.update(f.monic() for f,_ in h.factor_list()[1])
    candidates=[]
    for h in polys:
        for (lo,hi),_ in h.intervals(inf=0,sup=1,eps=S.Rational(1,10**32)):
            candidates.append((lo,hi,h))
    candidates.sort(key=lambda c:c[0])
    assert all(prev[1]<cur[0] for prev,cur in zip(candidates,candidates[1:]))
    for lo,hi,h in candidates:
        signs=[0 if t.rem(h).is_zero else interval_sign(t,lo,hi) for t in terms]
        assert None not in signs
        d,g0,U,V,W=signs[:5]
        hit=(g0==0 and min(U,V,W)>=0) if d>0 else any(signs[i]==0 and signs[i+1]<=0 for i in (5,7,9))
        if hit:return lo,hi
    return None
def main():
    rows=list(csv.DictReader((R/'times_reference.csv').open()))
    ids={r['id'] for r in rows if r['status']!='ok'}
    ids.update(r['id'] for r in csv.DictReader((R/'exact_spot.csv').open()) if r['check'] not in ('true','false'))
    exact=json.loads(Path('derived/exact.json').read_text())
    with (R/'fallback_exact.csv').open('w') as f:
        out=csv.writer(f);out.writerow(['id','status','lo','hi'])
        for key in sorted(ids):
            try:
                br=earliest(list(map(S.Rational,exact[key])))
                out.writerow([key,'hit' if br else 'miss',*(br or ('',''))])
            except Exception as e:out.writerow([key,'unresolved '+repr(e),'',''])
if __name__=='__main__':main()
