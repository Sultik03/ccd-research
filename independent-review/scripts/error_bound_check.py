# Independent re-derivation of the VF corner-evaluation forward error bound (Claude review, 2026-12-06).
# Written from the C++ source (avx.cpp:105-111, function_vf), NOT from the archive's vf_error_poly.py.
#
# Model: fl(a op b) = (a op b)(1+d), |d|<=u, RN binary64, no underflow/overflow.
# Each value is tracked as (m, E): m = bound on |exact value| / M, E = polynomial in u bounding |computed-exact| / M.
# Rules (standard, Higham Ch.3 style running bound):
#   add/sub : E = Ea + Eb + u*(m + Ea + Eb),   m given by an exact magnitude argument
#   mul by exactly-representable sigma in [0,1] then exact /2^p : E = Ea + u*(m + Ea)
#   mul by ROUNDED sigma_hat = sigma(1+d') (numerator > 2^53): E = Ea(1+u) + u*m_in + u*(m + Ea(1+u) + u*m_in)
#   FMA  fl(a*s + c) (single rounding):  E = Ea + Ec + u*(m + Ea + Ec)
# Polynomials are lists of Fractions (coefficient of u^i).
from fractions import Fraction as Fr

def P(*c): return [Fr(x) for x in c]
def padd(a, b):
    n = max(len(a), len(b)); return [(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(n)]
def pmulu(a): return [Fr(0)] + a
def pscale(a, k): return [k * x for x in a]

def rnd(m, E):            # one rounding of a value with exact magnitude <= m and inherited error E
    return padd(E, pmulu(padd(P(m), E)))

def sub(Ea, Eb, m): return rnd(m, padd(Ea, Eb))
def mul_sigma(Ea, m_in, m_out, rounded_param=False):
    E = Ea
    if rounded_param:     # sigma_hat - sigma = sigma*d', |d'|<=u:  |a_hat*sigma_hat - a*sigma| <= Ea(1+u) + u*m_in
        E = padd(padd(Ea, pmulu(Ea)), pmulu(P(m_in)))
    return rnd(m_out, E)
def fma(Ea, Ec, m): return rnd(m, padd(Ea, Ec))

def vf_bound(rounded_param=False, fma_lerp=False, fma_pt=False):
    Z = P(0)
    # x(tau) = fl(fl(fl(x1-x0)*n)/2^p + x0), |x1-x0|<=2M, |x(tau)|<=M
    d = sub(Z, Z, 2)
    if fma_lerp:
        # fl(d_hat*sigma + x0) with one rounding: E = Ed*sigma(+param) + u*(1 + ...)
        Ed = padd(padd(d, pmulu(d)), pmulu(P(2))) if rounded_param else d
        x = fma(Ed, Z, 1)
    else:
        x = rnd(1, mul_sigma(d, 2, 2, rounded_param))      # product (|.|<=2M) then + x0 (|.|<=M)
    # g_j = f_j - f_0 : |g|<=2M
    g = sub(x, x, 2)
    if fma_pt:
        # pt = fl(fl(g1*s1) + g2*s2) fused, then + f0  (one legal contraction pattern)
        g1s = mul_sigma(g, 2, 2, rounded_param)
        Eg2 = padd(padd(g, pmulu(g)), pmulu(P(2))) if rounded_param else g
        s = fma(Eg2, g1s, 4)
        pt = sub(s, x, 3)
    else:
        gs = mul_sigma(g, 2, 2, rounded_param)
        s = sub(gs, gs, 4)                                  # |g1 s1 + g2 s2| <= 4M  (u+v can reach 2 on box corners)
        pt = sub(s, x, 3)                                   # |(1-u-v)f0+u f1+v f2| <= 3M since |1-u-v|<=1
    F = sub(x, pt, 4)                                       # |v - pt| <= 4M
    return F

def ee_bound(rounded_param=False):
    Z = P(0)
    d = sub(Z, Z, 2); x = rnd(1, mul_sigma(d, 2, 2, rounded_param))
    e = sub(x, x, 2); va = sub(mul_sigma(e, 2, 2, rounded_param), x, 1)  # (ea1-ea0)*u + ea0 (ea0 carries error), |va|<=M
    return sub(va, va, 2)

u = Fr(1, 2**53)
def show(name, p):
    terms = " + ".join(f"{c}u^{i}" for i, c in enumerate(p) if c)
    val = sum(c * u**i for i, c in enumerate(p))
    print(f"{name:42s}: E/M <= {terms}\n{'':44s}= {float(val / u):.15f} u ; first-order {p[1]}u")
    return p[1]

if __name__ == "__main__":
    show("VF (source order, exact params)", vf_bound())
    show("EE (source order, exact params)", ee_bound())
    show("VF (params rounded: numerator > 2^53)", vf_bound(rounded_param=True))
    show("EE (params rounded: numerator > 2^53)", ee_bound(rounded_param=True))
    show("VF (hypothetical FMA in lerp)", vf_bound(fma_lerp=True))
    show("VF (hypothetical FMA in lerp and pt)", vf_bound(fma_lerp=True, fma_pt=True))
    # naive term-wise gamma_k bound (no magnitude cancellation), for comparison
    print("Naive gamma_k term-wise first-order VF bound: 2*4+1*2+8*8+4*6+2*5+1*3 =", 2*4+1*2+8*8+4*6+2*5+1*3, "u (does NOT prove 60u)")
