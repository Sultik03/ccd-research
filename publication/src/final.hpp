#pragma once
// Final ML investigation (Claude, 2026-12-07). Additive only: new policy ids >= 30.
#include "learning.hpp"
#include <cstdint>
#include <vector>
#include <fstream>
#include <string>
namespace fin {
constexpr int nf=13;
using F=std::array<double,nf>;
struct Node{int feature,left,right;double cut;std::array<double,3> v;};
struct Tree{
    std::vector<Node> nodes;
    void load(const char* path){std::ifstream in(path);int n;in>>n;nodes.resize(n);
        for(auto& x:nodes)in>>x.feature>>x.cut>>x.left>>x.right>>x.v[0]>>x.v[1]>>x.v[2];
        if(!in||n<1)throw std::runtime_error("bad fin tree");}
    // Higher score = preferred. Ties keep the base axis (the original rule's choice).
    inline int choose(const F& f,int mask,int base) const{
        int p=0;while(nodes[p].feature>=0){const auto& x=nodes[p];p=f[x.feature]<=x.cut?x.left:x.right;}
        const auto& s=nodes[p].v;int best=base;
        for(int a=0;a<3;a++)if((mask&(1<<a))&&s[a]>s[best])best=a;
        return best;}
};
inline Tree tree;
// Branchless complete tree of depth D (identical decisions to the pointer tree it was converted from).
struct Flat{
    int D=0;std::vector<int> feat;std::vector<double> cut;std::vector<std::array<double,3>> leaf;
    void load(const char* path){std::ifstream in(path);in>>D;int n=(1<<D)-1;feat.resize(n);cut.resize(n);leaf.resize(n+1);
        for(int i=0;i<n;i++)in>>feat[i]>>cut[i];for(auto& v:leaf)in>>v[0]>>v[1]>>v[2];if(!in||D<1||D>12)throw std::runtime_error("bad flat tree");}
    inline int choose(const F& f,int mask,int base) const{
        int i=0;for(int d=0;d<D;d++)i=2*i+1+int(f[feat[i]]>cut[i]);
        const auto& s=leaf[i-((1<<D)-1)];int best=base;
        for(int a=0;a<3;a++)if((mask&(1<<a))&&s[a]>s[best])best=a;
        return best;}
};
inline Flat flat;
inline int used=nf; // features actually needed by the loaded tree (prefix length)
// Features: 0-9 are the all-depth Phase 5 features; 10-12 are per-axis "kill proxies":
// how far half of the largest edge difference along the axis reaches into the smallest
// per-dimension slack of the corner hull towards excluding [-err,err], relative to hull width.
inline F features_lite(const ticcd::Array3& w,const ticcd::Array3& t,const study::Corners& c,const ticcd::Array3& err);
inline F features_recip(const ticcd::Array3& w,const ticcd::Array3& t,const study::Corners& c,const ticcd::Array3& err);
inline F features(const ticcd::Array3& w,const ticcd::Array3& t,const study::Corners& c,const ticcd::Array3& err,int need){
    if(need==6)return features_lite(w,t,c,err);
    if(need==60)return features_recip(w,t,c,err);
    F f{};
    double mx=0;
    for(int i=0;i<3;i++){f[i]=w[i];f[3+i]=w[i]/t[i];mx=std::max(mx,f[3+i]);}
    for(int i=3;i<6;i++)f[i]/=mx;
    f[6]=1.-w.maxCoeff();
    if(need<=7)return f;
    std::array<std::array<double,3>,3> E{}; // E[axis][dim]
    for(int a=0;a<3;a++){const int bit=4>>a;
        for(int k=0;k<3;k++){double e=0;for(int j=0;j<8;j++)if(!(j&bit))e=std::max(e,std::abs(c[k][j|bit]-c[k][j]));E[a][k]=e;}}
    double scale=0;
    for(int a=0;a<3;a++){f[7+a]=std::max({E[a][0],E[a][1],E[a][2]});scale=std::max(scale,f[7+a]);}
    if(scale>0)for(int i=7;i<10;i++)f[i]/=scale;
    if(need<=10)return f;
    std::array<double,3> s{},r{};
    for(int k=0;k<3;k++){double lo=c[k][0],hi=c[k][0];for(int j=1;j<8;j++){lo=std::min(lo,c[k][j]);hi=std::max(hi,c[k][j]);}
        s[k]=std::min(hi+err[k],err[k]-lo);r[k]=hi-lo;}
    for(int a=0;a<3;a++){double g=-1e300;for(int k=0;k<3;k++)if(r[k]>0)g=std::max(g,(.5*E[a][k]-s[k])/r[k]);f[10+a]=g<-1e299?-1:g;}
    return f;
}
// Lightweight extractor: only f3,f4,f5,f10,f11,f12, straight-line, bit-identical to features().
inline F features_lite(const ticcd::Array3& w,const ticcd::Array3& t,const study::Corners& c,const ticcd::Array3& err){
    F f{};
    const double r0=w[0]/t[0],r1=w[1]/t[1],r2=w[2]/t[2];
    const double mx=std::max(std::max(std::max(0.,r0),r1),r2);
    f[3]=r0/mx;f[4]=r1/mx;f[5]=r2/mx;
    static constexpr int P[3][4][2]={{{0,4},{1,5},{2,6},{3,7}},{{0,2},{1,3},{4,6},{5,7}},{{0,1},{2,3},{4,5},{6,7}}};
    double E[3][3],s[3],r[3];
    for(int k=0;k<3;k++){
        const auto& x=c[k];
        const double lo=std::min(std::min(std::min(x[0],x[1]),std::min(x[2],x[3])),std::min(std::min(x[4],x[5]),std::min(x[6],x[7])));
        const double hi=std::max(std::max(std::max(x[0],x[1]),std::max(x[2],x[3])),std::max(std::max(x[4],x[5]),std::max(x[6],x[7])));
        s[k]=std::min(hi+err[k],err[k]-lo);r[k]=hi-lo;
        for(int a=0;a<3;a++){
            const double d0=std::abs(x[P[a][0][1]]-x[P[a][0][0]]),d1=std::abs(x[P[a][1][1]]-x[P[a][1][0]]);
            const double d2=std::abs(x[P[a][2][1]]-x[P[a][2][0]]),d3=std::abs(x[P[a][3][1]]-x[P[a][3][0]]);
            E[a][k]=std::max(std::max(d0,d1),std::max(d2,d3));
        }
    }
    for(int a=0;a<3;a++){double g=-1e300;for(int k=0;k<3;k++)if(r[k]>0)g=std::max(g,(.5*E[a][k]-s[k])/r[k]);f[10+a]=g<-1e299?-1:g;}
    return f;
}
// Reciprocal variant of features_lite (7 divisions instead of 15). Values may differ from features() by a few ulps.
inline F features_recip(const ticcd::Array3& w,const ticcd::Array3& t,const study::Corners& c,const ticcd::Array3& err){
    F f{};
    const double r0=w[0]/t[0],r1=w[1]/t[1],r2=w[2]/t[2];
    const double im=1./std::max(std::max(std::max(0.,r0),r1),r2);
    f[3]=r0*im;f[4]=r1*im;f[5]=r2*im;
    static constexpr int P[3][4][2]={{{0,4},{1,5},{2,6},{3,7}},{{0,2},{1,3},{4,6},{5,7}},{{0,1},{2,3},{4,5},{6,7}}};
    double g[3]={-1e300,-1e300,-1e300};
    for(int k=0;k<3;k++){
        const auto& x=c[k];
        const double lo=std::min(std::min(std::min(x[0],x[1]),std::min(x[2],x[3])),std::min(std::min(x[4],x[5]),std::min(x[6],x[7])));
        const double hi=std::max(std::max(std::max(x[0],x[1]),std::max(x[2],x[3])),std::max(std::max(x[4],x[5]),std::max(x[6],x[7])));
        const double sk=std::min(hi+err[k],err[k]-lo),rk=hi-lo;
        if(!(rk>0))continue;
        const double ir=1./rk;
        for(int a=0;a<3;a++){
            const double d0=std::abs(x[P[a][0][1]]-x[P[a][0][0]]),d1=std::abs(x[P[a][1][1]]-x[P[a][1][0]]);
            const double d2=std::abs(x[P[a][2][1]]-x[P[a][2][0]]),d3=std::abs(x[P[a][3][1]]-x[P[a][3][0]]);
            g[a]=std::max(g[a],(.5*std::max(std::max(d0,d1),std::max(d2,d3))-sk)*ir);
        }
    }
    for(int a=0;a<3;a++)f[10+a]=g[a]<-1e299?-1:g[a];
    return f;
}
inline int warm=0;
struct Rec{int row,step,base,mask,teacher,choice;F f;};
inline bool tracing=false;inline std::vector<Rec> trace;inline int row=-1,step=0;
inline double noise=0;inline int noise_kind=0;inline uint64_t rng=1;
inline double uniform(){rng^=rng<<13;rng^=rng>>7;rng^=rng<<17;return (rng>>11)*0x1p-53;}
inline long sink=0;
}
