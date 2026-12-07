#include "policies.hpp"
#include "domain.hpp"
#include <tight_inclusion/avx.hpp>
#include <cfenv>
#include <cstdio>
#include <cstdlib>
using namespace ticcd;
using namespace study;
void check(bool ok){if(!ok){std::fputs("policy unit test failed\n",stderr);std::exit(1);}}
int main() {
    Interval3 box={Interval({0,0},{1,1}),Interval({1,2},{1,1}),Interval({1,1},{3,2})};
    std::array<double,8> t,td,u,ud,v,vd;
    convert_tuv_to_array(box,t,td,u,ud,v,vd);
    Corners c{};
    for(int j=0;j<8;j++){
        double T=t[j]/td[j],U=u[j]/ud[j],V=v[j]/vd[j];
        check(T==((j&4)?.5:0.) && U==((j&2)?.5:.25) && V==((j&1)?.75:.5));
        c[0][j]=2*T+3*U+4*V+8*T*U;
    }
    check(edge_score(c,0,false)==3 && edge_score(c,0,true)==1);
    check(edge_score(c,1,false)==1.75 && edge_score(c,1,true)==1);
    check(edge_score(c,2,false)==1 && edge_score(c,2,true)==0);
    Array3 w(.5,.25,.25),tol(.5,.01,.01);
    check(ranked_axis(2,w,tol,c,smear)==1);
    for(int j=0;j<8;j++)c[0][j]=(j&4)?3.:-1.;
    auto hit=analytical_halves(c,0,Array3::Zero());
    check(hit[0] && !hit[1]); // Direct midpoint is +1 and zero can only occur on lower half.
    for(int axis=0;axis<3;axis++)check(edge_score(c,axis,true)==0);
    Corners z{};check(ranked_axis(2,w,tol,z,hansen)==2);
    c[1][1]=NAN;check(ranked_axis(2,w,tol,c,smear)==2);
    Array3 eps=paper_filter(Array3(.1,2,4));
    check(eps[0]>=60*0x1p-53 && eps[1]>=480*0x1p-53 && eps[2]>=3840*0x1p-53);
    std::puts("PASS corner indexing, dyadic midpoint, eligibility, smear/Hansen, unequal widths, tie, degenerate and nonfinite fallback, filter bounds");
}
