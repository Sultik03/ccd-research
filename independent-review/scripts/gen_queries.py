# Generate VF test queries with EXACT, analytically known earliest root (Claude review, 2026-12-06).
# Run: python3 -I gen_queries.py <outdir>
# Every coordinate is checked to be exactly representable in binary64, and the
# root is verified in exact rational arithmetic.
import sys, os, random, math
from fractions import Fraction as Fr

def hx(x): return float(x).hex()

def write(fh, qid, pts, tstar, dtol, Ms):
    fh.write(qid + " " + " ".join(hx(c) for p in pts for c in p) +
             f" {hx(tstar)} {hx(dtol)} {hx(Ms)}\n")

def exact(x):
    """Return float x such that Fraction(x)==x, else None."""
    f = float(x)
    return f if Fr(f) == Fr(x) else None

def fixture(k, T=0):
    # Dec-3 fixture scaled by 2^k (archive definition). Contact P(1/2)=B, t*=1/2.
    S = Fr(2) ** k; s = Fr(1, 2**10) * S; d = Fr(1, 2**65) * S
    A = (s, 0, 0); B = (-d, 0, 0); C = (s, s, 0); p0 = (-d, 0, -s); p1 = (-d, 0, s)
    pts = [p0, A, B, C, p1, A, B, C]
    return [[exact(c) for c in p] for p in pts], float(s)

def vf_F(pts, t, u, v):
    P = [[Fr(c) for c in p] for p in pts]
    lin = lambda a, b: [a[i] + (b[i] - a[i]) * t for i in range(3)]
    p = lin(P[0], P[4]); a = lin(P[1], P[5]); b = lin(P[2], P[6]); c = lin(P[3], P[7])
    return [p[i] - (a[i] + u * (b[i] - a[i]) + v * (c[i] - a[i])) for i in range(3)]

def det3(m):
    return (m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1]) - m[0][1]*(m[1][0]*m[2][2]-m[1][2]*m[2][0])
            + m[0][2]*(m[1][0]*m[2][1]-m[1][1]*m[2][0]))

def random_contact(rng, T, L, gbits=20):
    """Translating triangle + moving point; relative motion is a translation, so F is
    affine in (t,u,v) and its zero set is a single point. We place it at t=1/2 and an
    interior (u,v). Returns pts or None if not exactly representable."""
    g = Fr(L) / 2**gbits
    def rv(): return [Fr(rng.randint(-2**gbits, 2**gbits)) * g for _ in range(3)]
    A, B, C = rv(), rv(), rv()
    a = [2 * x for x in rv()]                     # triangle velocity (even multiple of g)
    uu = Fr(rng.randint(1, 15), 16); vv = Fr(rng.randint(1, 15), 16)
    if uu + vv >= 1: return None
    P = [A[i] + uu * (B[i] - A[i]) + vv * (C[i] - A[i]) for i in range(3)]
    w = [2 * x for x in rv()]                     # point velocity
    Tv = [Fr(T)] * 3
    shift = lambda X, V, sgn: [Tv[i] + X[i] + sgn * V[i] / 2 for i in range(3)]
    pts = [shift(P, w, -1), shift(A, a, -1), shift(B, a, -1), shift(C, a, -1),
           shift(P, w, +1), shift(A, a, +1), shift(B, a, +1), shift(C, a, +1)]
    fl = [[exact(c) for c in p] for p in pts]
    if any(c is None for p in fl for c in p): return None
    # exact checks: F(1/2,uu,vv)=0 and the affine map is nonsingular -> unique root
    assert all(x == 0 for x in vf_F(fl, Fr(1, 2), uu, vv))
    rel = [w[i] - a[i] for i in range(3)]
    m = [[rel[i], -(B[i] - A[i]), -(C[i] - A[i])] for i in range(3)]
    if det3(m) == 0: return None
    return fl

def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    # 1. scaled fixture: archive scales + dense sweep; tolerance scaled (archive) and fixed 1e-6
    ks = sorted(set([-300, -40, -20, 0, 10, 20, 40, 60, 100] + list(range(-1000, 1001, 10)) + list(range(-15, 30))))
    with open(f"{out}/fixture_scaledtol.txt", "w") as fs, open(f"{out}/fixture_fixedtol.txt", "w") as ff:
        for k in ks:
            pts, s = fixture(k)
            if any(c is None for p in pts for c in p): continue
            write(fs, f"k={k}", pts, 0.5, 1e-6 * 2.0**k, s)
            write(ff, f"k={k}", pts, 0.5, 1e-6, s)
    # 2. random exact interior contacts, translated by T, geometry size L
    rng = random.Random(20261206)
    configs = [(0, 1.0), (0, 2.0**-20), (0, 2.0**-40), (0, 2.0**20)] + [(2.0**j, 1.0) for j in (5, 10, 15, 20, 25, 30)]
    for T, L in configs:
        name = f"rand_T{int(math.log2(T)) if T else 'none'}_L{int(math.log2(L))}"
        n = 0
        batch = []
        while n < 400:
            gb = 20 if T == 0 else min(20, 46 - int(math.log2(T / L)))
            q = random_contact(rng, T, L, gb)
            if q is None: continue
            batch.append(q); n += 1
        Ms = max(abs(c) for q in batch for p in q for c in p)
        with open(f"{out}/{name}.txt", "w") as fh:
            for i, q in enumerate(batch):
                write(fh, f"{name}#{i}", q, 0.5, 1e-6 * L, Ms)

if __name__ == "__main__":
    main()
