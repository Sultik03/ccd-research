# Check: child-box corner values of a multi-affine F equal averages of parent corner values (exact arithmetic),
# and measure float discrepancy vs direct evaluation, using the code's operation order.
import random, itertools, sys
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as Fr
from errsim import vf_float, vf_exact
random.seed(3); worst=0; exact_ok=True
for _ in range(3000):
    xs=[random.uniform(-1,1) for _ in range(8)]
    k=random.randint(1,20); t0=random.randint(0,2**k-1); u0=random.randint(0,2**k-1); v0=random.randint(0,2**k-1)
    box=[(Fr(t0,2**k),Fr(t0+1,2**k)),(Fr(u0,2**k),Fr(u0+1,2**k)),(Fr(v0,2**k),Fr(v0+1,2**k))]
    corner=lambda p:vf_exact(*xs,*p)
    ax=random.randint(0,2); lo,hi=box[ax]; mid=(lo+hi)/2
    for c in itertools.product([0,1],repeat=3):
        p=[box[j][c[j]] for j in range(3)]
        q=list(p); q[ax]=mid
        pl=list(p); pl[ax]=lo; ph=list(p); ph[ax]=hi
        avg=(corner(pl)+corner(ph))/2
        if corner(q)!=avg: exact_ok=False
        fq=lambda P: vf_float(*xs,*(float(P[0].numerator),float(P[0].denominator),float(P[1].numerator),float(P[1].denominator),float(P[2].numerator),float(P[2].denominator)))
        favg=(fq(pl)+fq(ph))/2
        worst=max(worst,abs(favg-fq(q)))
print("exact midpoint identity holds:",exact_ok," max float |avg - direct| =",worst)
