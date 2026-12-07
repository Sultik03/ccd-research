# Adversarial search for corner-evaluation rounding error (Claude review, 2026-12-06).
# Simulates avx.cpp function_vf / function_ee in binary64 (Python floats are IEEE RN binary64),
# including uint64 numerator -> double conversion (convert_tuv_to_array), and compares with exact rationals.
# Usage: python3 -I error_search.py SEED N_PER_STRATEGY
import random, sys
from fractions import Fraction as Fr
u = 2.0 ** -53

def vf_fl(x, tu, td, uu, ud, vu, vd):
    vt0, f0t0, f1t0, f2t0, vt1, f0t1, f1t1, f2t1 = x
    tu, td, uu, ud, vu, vd = map(float, (tu, td, uu, ud, vu, vd))   # uint64 -> double (RN), as in C++
    v = (vt1 - vt0) * tu / td + vt0
    f0 = (f0t1 - f0t0) * tu / td + f0t0
    f1 = (f1t1 - f1t0) * tu / td + f1t0
    f2 = (f2t1 - f2t0) * tu / td + f2t0
    pt = (f1 - f0) * uu / ud + (f2 - f0) * vu / vd + f0
    return v - pt

def vf_ex(x, t, uu, vv):
    X = [Fr(c) for c in x]
    L = lambda a, b: (b - a) * t + a
    v, f0, f1, f2 = L(X[0], X[4]), L(X[1], X[5]), L(X[2], X[6]), L(X[3], X[7])
    return v - ((f1 - f0) * uu + (f2 - f0) * vv + f0)

def ee_fl(x, tu, td, uu, ud, vu, vd):
    a0, a1, b0, b1, A0, A1, B0, B1 = x
    tu, td, uu, ud, vu, vd = map(float, (tu, td, uu, ud, vu, vd))
    ea0 = (A0 - a0) * tu / td + a0; ea1 = (A1 - a1) * tu / td + a1
    eb0 = (B0 - b0) * tu / td + b0; eb1 = (B1 - b1) * tu / td + b1
    va = (ea1 - ea0) * uu / ud + ea0; vb = (eb1 - eb0) * vu / vd + eb0
    return va - vb

def ee_ex(x, t, uu, vv):
    X = [Fr(c) for c in x]
    L = lambda a, b: (b - a) * t + a
    ea0, ea1, eb0, eb1 = L(X[0], X[4]), L(X[1], X[5]), L(X[2], X[6]), L(X[3], X[7])
    return ((ea1 - ea0) * uu + ea0) - ((eb1 - eb0) * vv + eb0)

def param(rng, mode):
    if mode == 'deep':      # denominator 2^54..2^63, odd numerator with > 53 significant bits
        p = rng.randint(54, 63); n = rng.randrange(1, 2**p, 2)
        while n.bit_length() <= 53: n = rng.randrange(1, 2**p, 2)
        return n, 2**p
    if mode == 'near1':     # parameter close to 1 (u+v near 2 at box corners)
        p = rng.randint(20, 52); return 2**p - rng.randint(1, 1000), 2**p
    p = rng.randint(0, 52); return rng.randint(0, 2**p), 2**p

def coord(rng, M, mode):
    if mode == 'full':   return rng.choice([-1, 1]) * M * (1 - rng.random() * 2**-rng.randint(0, 3))
    if mode == 'cancel': return rng.choice([-1, 1]) * M * (1 - rng.random() * 2**-rng.randint(20, 52))
    return rng.uniform(-M, M)

def run(seed, N):
    rng = random.Random(seed)
    strategies = [('random', 'mix', 'shallow'), ('M~1 deep', 'full', 'deep'), ('M~1 near1', 'full', 'near1'),
                  ('cancel deep', 'cancel', 'deep'), ('cancel near1', 'cancel', 'near1'), ('full shallow', 'full', 'shallow')]
    print(f"seed={seed} N/strategy={N}")
    print(f"{'kind':3} {'strategy':13} {'max err/(uM)':>13} {'>49uM':>6} {'>65uM':>6} {'>paper':>7} {'>auto':>6} {'n':>6}")
    worst = {}
    for kind, fl, ex in (('VF', vf_fl, vf_ex), ('EE', ee_fl, ee_ex)):
        for name, cmode, pmode in strategies:
            mx = 0.0; c49 = c65 = cpaper = cauto = 0; arg = None
            for _ in range(N):
                M0 = 2.0 ** rng.randint(-3, 3) * rng.uniform(0.9, 1.1) if cmode != 'mix' else 2.0 ** rng.randint(-60, 60)
                xs = [coord(rng, M0, cmode if cmode != 'mix' else rng.choice(['full', 'cancel', 'uni'])) for _ in range(8)]
                M = max(abs(c) for c in xs)
                if M == 0: continue
                (tu, td), (uu, ud), (vu, vd) = param(rng, pmode), param(rng, pmode), param(rng, pmode)
                err = abs(Fr(fl(xs, tu, td, uu, ud, vu, vd)) - ex(xs, Fr(tu, td), Fr(uu, ud), Fr(vu, vd)))
                r = float(err / (Fr(u) * Fr(M)))
                C = 60 if kind == 'VF' else 56
                c49 += r > (49 if kind == 'VF' else 42); c65 += r > (65 if kind == 'VF' else 58)
                cpaper += err > Fr(C * u) * Fr(max(M, 1.0)) ** 3
                cauto += err > Fr(C * u) * Fr(min(M, 1.0)) ** 3
                if r > mx: mx, arg = r, (xs, (tu, td), (uu, ud), (vu, vd))
            worst[(kind, name)] = (mx, arg)
            print(f"{kind:3} {name:13} {mx:13.4f} {c49:6d} {c65:6d} {cpaper:7d} {cauto:6d} {N:6d}")
    k = max(worst, key=lambda k: worst[k][0])
    print("overall worst:", k, worst[k][0])
    print("worst input (hex coords; params):", [c.hex() for c in worst[k][1][0]], worst[k][1][1:])

if __name__ == '__main__':
    run(int(sys.argv[1]) if len(sys.argv) > 1 else 7, int(sys.argv[2]) if len(sys.argv) > 2 else 5000)
