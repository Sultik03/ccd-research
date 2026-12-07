# Running forward-error bound (in units of M) for Tight Inclusion's corner evaluation,
# keeping every power of u. Operation order from avx.cpp (function_vf / function_ee).
# Assumes: round-to-nearest binary64, dyadic parameters in [0,1] converted exactly (numerator < 2^53),
# division by 2^p exact, no underflow/overflow, no FMA contraction. Polynomials = coefficient lists in u.
from fractions import Fraction as Fr
def add(a,b):
    n=max(len(a),len(b)); return [ (a[i] if i<len(a) else 0)+(b[i] if i<len(b) else 0) for i in range(n)]
def shift(a): return [0]+a           # multiply by u
def const(c): return [Fr(c)]
def addsub(ea,eb,mag):  # err <= ea+eb+u*(mag+ea+eb)
    s=add(ea,eb); return add(s, shift(add(const(mag),s)))
def mulparam(ea,mag):   # err <= ea+u*(mag+ea)   (sigma<=1)
    return add(ea, shift(add(const(mag),ea)))
Z=const(0)
e_x=addsub(mulparam(addsub(Z,Z,2),2),Z,1)
e_F=addsub(e_x, addsub(addsub(mulparam(addsub(e_x,e_x,2),2),mulparam(addsub(e_x,e_x,2),2),4),e_x,3), 4)
e_va=addsub(mulparam(addsub(e_x,e_x,2),2),e_x,1)
e_FE=addsub(e_va,e_va,2)
u=Fr(1,2**53)
for name,p in (("VF",e_F),("EE",e_FE)):
    terms=" + ".join(f"{int(c)}u^{i}" for i,c in enumerate(p) if c)
    val=sum(c*u**i for i,c in enumerate(p))
    print(f"{name}: E/M <= {terms}\n    = {float(val/u):.15f} u")
