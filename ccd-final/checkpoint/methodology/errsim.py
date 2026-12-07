# Simulate Tight Inclusion's function_vf / function_ee corner evaluation in binary64
# (same operation order as src/tight_inclusion/avx.cpp) and compare with exact rationals.
import random, sys
from fractions import Fraction as Fr
u = 2.0**-53
C_VF = 6.661338147750939e-15; C_EE = 6.217248937900877e-15
def vf_float(vt0,f0t0,f1t0,f2t0,vt1,f0t1,f1t1,f2t1,tu,td,uu,ud,vu,vd):
    v=(vt1-vt0)*tu/td+vt0; f0=(f0t1-f0t0)*tu/td+f0t0
    f1=(f1t1-f1t0)*tu/td+f1t0; f2=(f2t1-f2t0)*tu/td+f2t0
    pt=(f1-f0)*uu/ud+(f2-f0)*vu/vd+f0
    return v-pt
def vf_exact(vt0,f0t0,f1t0,f2t0,vt1,f0t1,f1t1,f2t1,t,uu,vv):
    F=[Fr(x) for x in (vt0,f0t0,f1t0,f2t0,vt1,f0t1,f1t1,f2t1)]
    lin=lambda a,b:(b-a)*t+a
    v=lin(F[0],F[4]);f0=lin(F[1],F[5]);f1=lin(F[2],F[6]);f2=lin(F[3],F[7])
    return v-((f1-f0)*uu+(f2-f0)*vv+f0)
def ee_float(a0,a1,b0,b1,A0,A1,B0,B1,tu,td,uu,ud,vu,vd):
    ea0=(A0-a0)*tu/td+a0; ea1=(A1-a1)*tu/td+a1; eb0=(B0-b0)*tu/td+b0; eb1=(B1-b1)*tu/td+b1
    va=(ea1-ea0)*uu/ud+ea0; vb=(eb1-eb0)*vu/vd+eb0
    return va-vb
def ee_exact(a0,a1,b0,b1,A0,A1,B0,B1,t,uu,vv):
    F=[Fr(x) for x in (a0,a1,b0,b1,A0,A1,B0,B1)]
    lin=lambda a,b:(b-a)*t+a
    ea0=lin(F[0],F[4]);ea1=lin(F[1],F[5]);eb0=lin(F[2],F[6]);eb1=lin(F[3],F[7])
    return (ea1-ea0)*uu+ea0-((eb1-eb0)*vv+eb0)
def rnd_coord(M):
    # mixture: random, near-cancelling, powers of two
    r=random.random()
    if r<0.3: return random.uniform(-M,M)
    if r<0.6: return M*(1-random.random()*2**-random.randint(1,50))*random.choice([-1,1])
    return random.choice([-1,1])*M*2.0**-random.randint(0,60)
def rnd_param(maxpow=40):
    k=random.randint(0,maxpow); n=random.randint(0,2**k)
    return n,2**k
def main():
    random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 1)
    worst={'vf':0,'ee':0}
    N=int(sys.argv[2]) if len(sys.argv)>2 else 20000
    for kind in ('vf','ee'):
        for _ in range(N):
            M0=2.0**random.randint(-60,60)
            xs=[rnd_coord(M0) for _ in range(8)]
            M=max(abs(x) for x in xs)
            if M==0: continue
            (tu,td),(uu,ud),(vu,vd)=rnd_param(),rnd_param(),rnd_param()
            if kind=='vf':
                fl=vf_float(*xs,float(tu),float(td),float(uu),float(ud),float(vu),float(vd))
                ex=vf_exact(*xs,Fr(tu,td),Fr(uu,ud),Fr(vu,vd))
            else:
                fl=ee_float(*xs,float(tu),float(td),float(uu),float(ud),float(vu),float(vd))
                ex=ee_exact(*xs,Fr(tu,td),Fr(uu,ud),Fr(vu,vd))
            err=abs(Fr(fl)-ex)
            ratio=float(err/(Fr(u)*Fr(M)))
            worst[kind]=max(worst[kind],ratio)
    print('max observed error / (u*M):',worst, ' paper constants in units of u: VF',C_VF/u,'EE',C_EE/u)

if __name__=='__main__':
    main()
