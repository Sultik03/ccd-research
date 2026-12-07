#pragma once
#include <tight_inclusion/types.hpp>
#include <algorithm>
#include <array>
#include <cmath>
#include <limits>
namespace study {
using Corners=std::array<std::array<double,8>,3>;
enum Mode { width=1,hansen,smear,explicit_look,analytic,plumbing };
inline int policy=plumbing;
struct Stats {long tests=0,splits=0,cap=0,overflow=0,depth=0,zero=0,fallback=0,probes=0,disagree=0,score_diff=0,tied=0;};
inline Stats stats;
#ifdef OBSERVE
#define NOTE(expr) do {expr;} while(0)
#else
#define NOTE(expr) do {} while(0)
#endif
inline double edge_score(const Corners& c,int axis,bool use_hansen) {
    const int bit=4>>axis;
    double score=0.;
    for(const auto& row:c) {
        double lo=INFINITY,hi=-INFINITY;
        for(int j=0;j<8;j++) if(!(j&bit)) {
            const double d=row[j|bit]-row[j];
            if(!std::isfinite(d)) return NAN;
            lo=std::min(lo,d);hi=std::max(hi,d);
        }
        score=std::max(score,use_hansen ? hi-lo : std::max(std::abs(lo),std::abs(hi)));
    }
    return score;
}
inline int ranked_axis(int base,const ticcd::Array3& w,const ticcd::Array3& tol,const Corners& c,int mode) {
    double best=-1;int choice=base;
    for(int j=0;j<3;j++){
        int a=(base+j)%3;
        if(w[a]<=tol[a])continue;
        const double score=mode==width?w[a]:edge_score(c,a,mode==hansen);
        if(!std::isfinite(score)){NOTE(++stats.fallback);return base;}
        if(score>best){best=score;choice=a;}
    }
    if(best<=0){NOTE(++stats.zero);return base;}
    return choice;
}
// Each half has four inherited corner values and four shared midpoints.
inline std::array<bool,2> analytical_halves(const Corners& c,int axis,const ticcd::Array3& err) {
    const int bit=4>>axis;
    std::array<bool,2> live={true,true};
    for(int k=0;k<3;k++) {
        double lo[2]={INFINITY,INFINITY},hi[2]={-INFINITY,-INFINITY};
        for(int j=0;j<8;j++) if(!(j&bit)) {
            const double a=c[k][j],b=c[k][j|bit],m=(a+b)*.5;
            lo[0]=std::min(lo[0],std::min(a,m));hi[0]=std::max(hi[0],std::max(a,m));
            lo[1]=std::min(lo[1],std::min(b,m));hi[1]=std::max(hi[1],std::max(b,m));
        }
        for(int side=0;side<2;side++) live[side]=live[side] && lo[side]<=err[k] && hi[side]>=-err[k];
    }
    return live;
}
}
