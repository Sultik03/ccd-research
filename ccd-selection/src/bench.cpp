#include <tight_inclusion/ccd.hpp>
#include <Eigen/Geometry>
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdlib>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <numeric>
#include <random>
#include <string>
#include <sys/time.h>
#include <vector>
using V=ticcd::Vector3;
using A=ticcd::Array3;
using Method=ticcd::CCDRootFindingMethod;
using Clock=std::chrono::steady_clock;
using NS=std::chrono::nanoseconds;
struct Query {std::array<V,8> p; A err; bool vf;};
struct Result {bool hit;double toi,tolerance;};
std::vector<Query> load(){
    std::ifstream xyz("inputs/xyz.bin",std::ios::binary),types("inputs/vf.bin",std::ios::binary);
    std::vector<Query> queries;
    for(char vf;types.get(vf);){
        Query q;q.vf=vf!=0;A peak=A::Ones();
        for(V& v:q.p){xyz.read(reinterpret_cast<char*>(v.data()),24);peak=peak.max(v.array().abs());}
        if(!xyz)throw std::runtime_error("short geometry file");
        q.err=(q.vf?6.661338147750939e-15:6.217248937900877e-15)*peak.cube();
        queries.push_back(q);
    }
    if(queries.empty()||xyz.peek()!=std::ifstream::traits_type::eof())throw std::runtime_error("invalid input");
    return queries;
}
Result solve(const Query& q,int method,bool automatic=false,double tmax=1,long cap=-1,bool nozero=false){
    auto fn=q.vf?ticcd::vertexFaceCCD:ticcd::edgeEdgeCCD;
    const auto& p=q.p;
    Result r{false,std::numeric_limits<double>::quiet_NaN(),std::numeric_limits<double>::quiet_NaN()};
    r.hit=fn(p[0],p[1],p[2],p[3],p[4],p[5],p[6],p[7],automatic?A::Constant(-1):q.err,
             0,r.toi,1e-6,tmax,cap,r.tolerance,nozero,
             method==0?Method::BREADTH_FIRST_SEARCH:Method::DEPTH_FIRST_SEARCH);
    return r;
}
struct Features {double separation2,motion2,scale2,shape,separation_swept2,short_ratio,peak;};
__attribute__((noinline)) Features features(const Query& q){
    const auto& p=q.p;int n=q.vf?1:2;
    V lo=p[0],hi=p[0],lb=p[n],hb=p[n],slo=lo,shi=hi,slb=lb,shb=hb;
    double motion2=0,peak=0;
    for(int i=0;i<4;++i){
        if(i<n){lo=lo.cwiseMin(p[i]);hi=hi.cwiseMax(p[i]);}
        else {lb=lb.cwiseMin(p[i]);hb=hb.cwiseMax(p[i]);}
        for(int j=i;j<8;j+=4){
            peak=std::max(peak,p[j].cwiseAbs().maxCoeff());
            if(i<n){slo=slo.cwiseMin(p[j]);shi=shi.cwiseMax(p[j]);}
            else {slb=slb.cwiseMin(p[j]);shb=shb.cwiseMax(p[j]);}
        }
    }
    for(int i=0;i<n;++i)for(int j=n;j<4;++j)
        motion2=std::max(motion2,((p[i+4]-p[i])-(p[j+4]-p[j])).squaredNorm());
    auto gap=[](const V& l,const V& h,const V& b,const V& e){
        return (l-e).cwiseMax(b-h).cwiseMax(0.0).squaredNorm();};
    V a=q.vf?p[2]-p[1]:p[1]-p[0], b=q.vf?p[3]-p[1]:p[3]-p[2];
    double aa=a.squaredNorm(),bb=b.squaredNorm(),scale=std::max(aa,bb);
    double shape=aa*bb>0?a.cross(b).squaredNorm()/(aa*bb):0.;
    return {gap(lo,hi,lb,hb),motion2,scale,shape,gap(slo,shi,slb,shb),scale>0?std::min(aa,bb)/scale:0,peak};
}
__attribute__((noinline)) int untrained(const Features& f){
    if(f.shape<.1)return f.motion2>f.scale2;
    if(f.short_ratio<.05)return f.separation2==0;
    return f.motion2>f.scale2*.25 && f.separation_swept2==0;
}
void alarm_ms(long ms){struct itimerval timer{};timer.it_value.tv_sec=ms/1000;timer.it_value.tv_usec=(ms%1000)*1000;setitimer(ITIMER_REAL,&timer,nullptr);}
long ns(Clock::time_point a,Clock::time_point b){return std::chrono::duration_cast<NS>(b-a).count();}
#ifndef CCD_KERNELS_ONLY
int main(int argc,char** argv){
    if(argc<4)return 1;
    auto qs=load();std::ifstream order(argv[2]);std::vector<int> ids;
    for(int x;order>>x;)ids.push_back(x);
    std::string mode=argv[1];int arg=std::stoi(argv[3]);
    std::cout<<std::setprecision(17);
    // Warm this native process using the same Release code and data, outside both timers.
    if(mode=="detail" || mode=="batch"){
        volatile double warm=0;
        for(size_t j=0;j<std::min<size_t>(128,ids.size());++j){
            const auto& q=qs[ids[j]];
            if(mode=="detail"||arg<=2||arg>=8){
                for(int m:{0,1}){auto r=solve(q,m);warm+=r.hit;}
            }
            else{auto f=features(q);warm+=untrained(f)+f.shape+f.peak;}
        }
        (void)warm;
    }
    if(mode=="screen"||mode=="auto"){
        int start=argc>4?std::stoi(argv[4]):0; int limit=argc>5?std::stoi(argv[5]):400;
        for(int k=start;k<(int)ids.size();++k){
            int i=ids[k];alarm_ms(limit);auto t0=Clock::now();auto r=solve(qs.at(i),arg,mode=="auto");auto t1=Clock::now();alarm_ms(0);
            std::cout<<i<<','<<r.hit<<','<<r.toi<<','<<r.tolerance<<','<<ns(t0,t1)<<std::endl;
        }
    }else if(mode=="detail"){
        bool first=arg%2==0;
        struct Pair{Result r[2];long time[2];};std::vector<Pair> out(ids.size());
        for(size_t k=0;k<ids.size();++k){
            auto& q=qs.at(ids[k]);auto& row=out[k];
            for(int a=0;a<2;++a){
                int m=a^int(first);auto t0=Clock::now();row.r[m]=solve(q,m);auto t1=Clock::now();row.time[m]=ns(t0,t1);
            }first=!first;
        }
        for(size_t k=0;k<ids.size();++k){
            const auto& p=out[k];std::cout<<ids[k]<<','<<p.time[0]<<','<<p.time[1]<<','<<p.r[0].hit<<','<<p.r[0].toi<<','<<p.r[1].hit<<','<<p.r[1].toi<<'\n';
        }
    }else if(mode=="features"){
        for(int i:ids){auto f=features(qs.at(i));std::cout<<i<<','<<f.separation2<<','<<f.motion2<<','<<f.scale2<<','<<f.shape<<','<<f.separation_swept2<<','<<f.short_ratio<<','<<f.peak<<','<<untrained(f)<<'\n';}
    }else if(mode=="batch"){
        std::vector<unsigned char> action(qs.size());
        std::vector<Features> cached;
        if(arg==2){std::ifstream f(argv[4],std::ios::binary);f.read(reinterpret_cast<char*>(action.data()),action.size());if(!f)return 2;}
        if(arg==6)for(auto& q:qs)cached.push_back(features(q));
        int passes=argc>5?std::stoi(argv[5]):1;
        double checksum=0;long hits=0;
        auto t0=Clock::now();
        for(int j=0;j<passes;++j)for(int i:ids){
            const auto& q=qs[i];
            if(arg<=2||arg==8||arg==9){
                int m=arg==2?action[i]:(arg==8?untrained(features(q)):(arg==9?int(q.vf):arg));
                auto r=solve(q,m);hits+=r.hit;if(std::isfinite(r.toi))checksum+=r.toi;
            }else if(arg==3){auto f=features(q);checksum+=f.shape+f.separation2+f.motion2+f.scale2+f.separation_swept2+f.short_ratio+f.peak;}
            else if(arg==4){checksum+=untrained(features(q));}
            else if(arg==5){checksum+=q.vf;}
            else if(arg==6){checksum+=untrained(cached[i]);}
            else if(arg==7){A peak=A::Ones();for(const auto& v:q.p)peak=peak.max(v.array().abs());checksum+=(peak.cube()*(q.vf?6.661338147750939e-15:6.217248937900877e-15)).sum();}
        }
        auto t1=Clock::now();std::cout<<ns(t0,t1)<<','<<hits<<','<<checksum<<'\n';
    }else if(mode=="controls"){
        for(int i:ids)for(int m:{0,1})for(bool aut:{false,true})for(double horizon:{1.,.25})for(long cap:{-1L,2L}){
            auto r=solve(qs[i],m,aut,horizon,cap);std::cout<<i<<','<<m<<','<<aut<<','<<horizon<<','<<cap<<','<<r.hit<<','<<r.toi<<','<<r.tolerance<<'\n';}
    }
}

#endif
