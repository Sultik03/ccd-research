#include <tight_inclusion/ccd.hpp>
#include <cstdio>
#include <cmath>
#include <algorithm>
using namespace ticcd;
int main(){
  const double C=6.661338147750939e-15;
  printf("k   M         auto_hit auto_toi        paperEq5_hit paper_toi    linear50uM_hit lin_toi\n");
  for(int k: {-300,-40,-20,0,10,20,40,60,100}){
    double S=std::ldexp(1.0,k), s=std::ldexp(1.0,-10)*S, d=std::ldexp(1.0,-65)*S;
    Vector3 A(s,0,0),B(-d,0,0),Cc(s,s,0), p0(-d,0,-s), p1(-d,0,s);
    double M[3]={s,s,s}; // per-axis max |coord| over 8 vertices
    Array3 automatic(-1,-1,-1), paper, lin;
    for(int i=0;i<3;i++){ paper[i]=C*std::pow(std::max(M[i],1.0),3); lin[i]=50*std::ldexp(1.0,-53)*M[i]+std::ldexp(1.0,-1000);}
    double toi1,toi2,toi3,ot;
    bool h1=vertexFaceCCD(p0,A,B,Cc,p1,A,B,Cc,automatic,0,toi1,1e-6*S,1,1000000,ot);
    bool h2=vertexFaceCCD(p0,A,B,Cc,p1,A,B,Cc,paper,0,toi2,1e-6*S,1,1000000,ot);
    bool h3=vertexFaceCCD(p0,A,B,Cc,p1,A,B,Cc,lin,0,toi3,1e-6*S,1,1000000,ot);
    printf("%4d %.3e %d %.12g   %d %.12g   %d %.12g\n",k,s,h1,toi1,h2,toi2,h3,toi3);
  }
}
