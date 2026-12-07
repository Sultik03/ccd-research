// Does rational TI honour minimum separation ms? (Claude review)
// Point moves parallel to the triangle plane at height h=1e-3 over the triangle interior: exact min distance = h.
// With ms = 1e-2 > h a ms-aware solver must report a hit (README: collision reported if distance < ms).
#include <tight_inclusion/ccd.hpp>
#include <tight_inclusion/rational/ccd.hpp>
#include <cstdio>
#include <cmath>
using namespace ticcd;
int main(){
  const double h=0.0009765625; // 2^-10, exact
  Vector3 A(0,0,0),B(1,0,0),C(0,1,0), p0(0.25,0.25,h), p1(0.5,0.25,h);
  for(double ms: {0.0, 0.0078125 /*2^-7 > h*/}){
    double toi_f=INFINITY,ot; double toi_r=INFINITY;
    bool hf=vertexFaceCCD(p0,A,B,C,p1,A,B,C,Array3(-1,-1,-1),ms,toi_f,1e-6,1.0,1000000,ot);
    bool hr=rational::vertexFaceCCD(p0,A,B,C,p1,A,B,C,Array3(-1,-1,-1),ms,toi_r);
    std::printf("ms=%g (h=%g): float TI hit=%d toi=%g | rational TI hit=%d toi=%g\n",ms,h,hf,toi_f,hr,toi_r);
  }
}
