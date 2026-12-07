// Accuracy of get_numerical_error (Eigen vectorized pow) vs exactly-rounded 60u*min(M,1)^3 (Claude review).
#include <tight_inclusion/interval_root_finder.hpp>
#include <cstdio>
#include <cmath>
#include <random>
using namespace ticcd;
int main(){
  std::mt19937_64 rng(1);
  std::uniform_real_distribution<double> U(0.5,1.0);
  const double C=6.661338147750939e-15;
  long n=0, below=0, above=0; double worst_rel_low=0, worst_rel_high=0;
  for(int e=-320;e<=0;e++) for(int r=0;r<2000;r++){
    double M=std::ldexp(U(rng),e); if(M>1) M=1;
    std::vector<Vector3> v={Vector3(M,M*0.5,-M),Vector3(0,0,0)};
    Array3 got=get_numerical_error(v,true,false);
    long double ref=(long double)C*(long double)M*(long double)M*(long double)M; // 64-bit mantissa reference
    for(int k=0;k<3;k++){
      double Mk = k==1? M*0.5 : M;
      long double refk=(long double)C*(long double)Mk*(long double)Mk*(long double)Mk;
      if(refk==0) continue;
      long double rel=((long double)got[k]-refk)/refk; n++;
      if(rel<0){below++; if(-rel>worst_rel_low) worst_rel_low=-rel;}
      if(rel>0){above++; if(rel>worst_rel_high) worst_rel_high=rel;}
    }
  }
  printf("samples=%ld below_ref=%ld above_ref=%ld worst_rel_low=%.3e (=%.2f u) worst_rel_high=%.3e (=%.2f u)\n",
    n,below,above,worst_rel_low,worst_rel_low/std::ldexp(1.0,-53),worst_rel_high,worst_rel_high/std::ldexp(1.0,-53));
  // underflow threshold of the automatic filter
  for(int e=-360;e>=-380;e--){ double M=std::ldexp(1.0,e); std::vector<Vector3> v={Vector3(M,M,M)};
    Array3 g=get_numerical_error(v,true,false); if(g[0]==0){printf("auto filter underflows to 0 at M=2^%d\n",e);break;} }
}
