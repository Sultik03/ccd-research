# Root-box x-axis test of the Dec 3 fixture, scaled exactly by 2^k.
from fractions import Fraction as Fr
import itertools
C=6.661338147750939e-15
def vf(vt0,f0t0,f1t0,f2t0,vt1,f0t1,f1t1,f2t1,t,uu,vv):
    v=(vt1-vt0)*t+vt0; f0=(f0t1-f0t0)*t+f0t0; f1=(f1t1-f1t0)*t+f1t0; f2=(f2t1-f2t0)*t+f2t0
    return v-((f1-f0)*uu+(f2-f0)*vv+f0)
print(" k      M(x)        maxcorner_x     code_filter   paper_filter  code_prunes paper_prunes")
for k in [-300,-40,-20,0,10,20,40,60,100]:
    S=2.0**k; s=2.0**-10*S; d=2.0**-65*S
    # x coords: p, A, B, C at t0 and t1 (stationary triangle)
    x=( -d, s, -d, s,  -d, s, -d, s)
    M=max(abs(c) for c in x)
    vals=[vf(*x,t,uu,vv) for t,uu,vv in itertools.product([0.0,1.0],repeat=3)]
    mx=max(vals); mn=min(vals)
    code=C*min(M,1.0)**3; paper=C*max(M,1.0)**3
    pr=lambda e: (mn>e or mx<-e)
    print(f"{k:4d} {M:12.4e} {mx:14.4e} {code:13.4e} {paper:13.4e} {str(pr(code)):>10} {str(pr(paper)):>10}")
