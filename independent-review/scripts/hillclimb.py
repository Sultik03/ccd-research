# Local search maximizing VF corner error/(uM) (Claude review). Usage: python3 -I hillclimb.py SEED ITERS
import random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as Fr
from error_search import vf_fl, vf_ex, u
rng = random.Random(int(sys.argv[1])); iters = int(sys.argv[2])
def score(s):
    xs, P = s; M = max(abs(c) for c in xs)
    (tu,td),(uu,ud),(vu,vd) = P
    e = abs(Fr(vf_fl(xs,tu,td,uu,ud,vu,vd)) - vf_ex(xs,Fr(tu,td),Fr(uu,ud),Fr(vu,vd)))
    return float(e/(Fr(u)*Fr(M)))
best_all = 0
for restart in range(8):
    xs = [rng.choice([-1,1])*(1-rng.random()*2**-rng.randint(20,52)) for _ in range(8)]
    P = [(2**p - rng.randint(1,1000), 2**p) for p in (rng.randint(20,52) for _ in range(3))]
    s = (xs, P); b = score(s)
    for it in range(iters):
        xs2 = list(s[0]); P2 = list(s[1])
        if rng.random() < 0.7:
            i = rng.randrange(8); xs2[i] = xs2[i] + rng.choice([-1,1])*abs(xs2[i])*2.0**-rng.randint(40,53)*rng.randint(1,64)
            if abs(xs2[i]) > 1: continue
        else:
            j = rng.randrange(3); n,d = P2[j]; n = min(d, max(0, n + rng.randint(-50,50))); P2[j] = (n,d)
        c = score((xs2,P2))
        if c >= b: s, b = (xs2,P2), c
    best_all = max(best_all, b); print(f"restart {restart}: best {b:.4f} u*M")
print(f"overall best {best_all:.4f} u*M (bound 49u*M)")
