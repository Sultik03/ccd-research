// Rational Tight Inclusion harness (Claude review). Same input format as filter_harness.
// Usage: rational_harness queries.txt [ms]
// Calls ticcd::rational::vertexFaceCCD (public API) with err={-1,-1,-1} AND err={0,0,0}, and the given ms.
#include <tight_inclusion/rational/ccd.hpp>
#include <cstdio>
#include <cmath>
#include <cstdlib>
#include <chrono>
using namespace ticcd;
int main(int argc,char**argv){
  FILE*f=std::fopen(argv[1],"r"); double ms=argc>2?std::atof(argv[2]):0.0;
  std::printf("id,err,ms,hit,toi,tstar,miss,late,ms_elapsed\n");
  char id[256];
  while(std::fscanf(f,"%255s",id)==1){
    double c[24],tstar,dtol,Ms; for(int i=0;i<24;i++) if(std::fscanf(f,"%la",&c[i])!=1) return 4;
    if(std::fscanf(f,"%la %la %la",&tstar,&dtol,&Ms)!=3) return 4;
    Vector3 P[8]; for(int j=0;j<8;j++) P[j]=Vector3(c[3*j],c[3*j+1],c[3*j+2]);
    for(int e=0;e<2;e++){
      Array3 err = e==0? Array3(-1,-1,-1) : Array3(0,0,0);
      double toi=INFINITY; auto t0=std::chrono::steady_clock::now();
      bool hit=rational::vertexFaceCCD(P[0],P[1],P[2],P[3],P[4],P[5],P[6],P[7],err,ms,toi);
      double el=std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-t0).count();
      bool has=std::isfinite(tstar);
      std::printf("%s,%s,%g,%d,%.17g,%.17g,%d,%d,%.3f\n",id,e==0?"auto":"zero",ms,(int)hit,toi,tstar,(int)(has&&!hit),(int)(hit&&has&&toi>tstar),el);
    }
  }
}
