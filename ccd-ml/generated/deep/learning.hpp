#pragma once
#include "policies.hpp"
#include <array>
#include <vector>
#include <fstream>
#include <stdexcept>
namespace ml {
constexpr int gate=8, nf=10;
using Features=std::array<double,nf>;
struct Node {int feature,left,right; double cut; std::array<double,3> values;};
struct Model {
    int family=0,n=0;double advantage=0;
    std::array<std::array<double,nf+1>,3> weight{};
    std::vector<Node> nodes;
    void load(const char* file) {
        std::ifstream in(file); int count;
        if(!(in>>family>>n>>advantage>>count) || (n!=7 && n!=10)) throw std::runtime_error("bad model header");
        if(family==0) for(auto& row:weight) for(int i=0;i<=n;i++) in>>row[i];
        else {nodes.resize(count);for(auto& v:nodes)in>>v.feature>>v.cut>>v.left>>v.right>>v.values[0]>>v.values[1]>>v.values[2];}
        if(!in)throw std::runtime_error("truncated model");
    }
    int choose(const Features& f,int mask,int base) const {
        std::array<double,3> scores{};
        if(family==0){
            for(int a=0;a<3;a++){scores[a]=weight[a][0];for(int j=0;j<n;j++)scores[a]+=weight[a][j+1]*f[j];}
        }else{
            int pos=0;
            while(nodes[pos].feature>=0){const auto& v=nodes[pos];pos=f[v.feature]<=v.cut?v.left:v.right;}
            scores=nodes[pos].values;
        }
        int best=base;
        for(int a=0;a<3;a++)if((mask&(1<<a)) && scores[a]<scores[best])best=a;
        return std::isfinite(scores[base]) && std::isfinite(scores[best]) && scores[base]-scores[best]>advantage ? best:base;
    }
};
inline Model model;
inline int event=0,target=-1,forced=-1;
inline std::array<int,gate> sampled{};
inline int tick=0,slot=0,entries=0;

inline size_t cursor=0;
inline std::vector<unsigned char>* tape=nullptr;
struct State {ticcd::Array3 w,t;study::Corners c;Features f{};int mask=0,base=-1,smear=-1,look=-1,teacher=-1;};
inline std::array<State,gate> states;
inline long deviations=0,opportunities=0;
inline int eligible(const ticcd::Array3& w,const ticcd::Array3& t){
    return (w[0]>t[0]) | ((w[1]>t[1])<<1) | ((w[2]>t[2])<<2);
}
inline Features features(const ticcd::Array3& w,const ticcd::Array3& t,const study::Corners& c,int index,int n) {
    Features f{};
    double mx=0;
    for(int i=0;i<3;i++){f[i]=w[i];f[3+i]=w[i]/t[i];mx=std::max(mx,f[3+i]);}
    for(int i=3;i<6;i++)f[i]/=mx;
    f[6]=1.-w.maxCoeff();
    if(n>7){
        double scale=0;
        for(int i=0;i<3;i++){
            for(const auto& row:c) f[7+i]=std::max(f[7+i],std::abs(row[4>>i]-row[0]));
            scale=std::max(scale,f[7+i]);
        }
        if(scale>0)for(int i=7;i<10;i++)f[i]/=scale;
    }
    return f;
}
}
