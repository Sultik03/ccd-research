"""Evaluate the independent error recurrence exactly at binary64 u; compare the full polynomials."""
from fractions import Fraction as F
u=F(1,2**53)
def rnd(m,e):return e+u*(m+e)
def scaled(m,e,rounded):
    inherited=e+(u*(m+e) if rounded else 0)
    return rnd(m,inherited)
for rounded,coeff in [(False,[49,190,395,512,426,220,64,8]),(True,[65,320,879,1580,1946,1654,956,360,80,8])]:
    lerp=rnd(1,scaled(2,rnd(2,0),rounded))
    edge=rnd(2,2*lerp)
    product=scaled(2,edge,rounded)
    result=rnd(4,lerp+rnd(3,lerp+rnd(4,2*product)))
    assert result==sum(c*u**i for i,c in enumerate(coeff,1))
    print('rounded_numerator',rounded,'first_order',coeff[0], 'ceiling_in_u',(result/u).__ceil__())
