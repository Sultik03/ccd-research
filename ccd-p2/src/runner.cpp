#include "domain.hpp"
#include "policies.hpp"
#include <chrono>
#include <cfenv>
#include <immintrin.h>
#include <cstdio>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <string>
#include <vector>
struct Query {Vertices v;double dt;ticcd::Array3 m,scene,err;bool ok;};
struct Answer {bool hit;double toi,tol;};
Answer solve(const Query& q) {
    const auto& v=q.v; double t=INFINITY,ot=0;
    bool hit=ticcd::vertexFaceCCD(v[0],v[1],v[2],v[3],v[4],v[5],v[6],v[7],q.err,0,t,q.dt,1,1000000,ot,false,ticcd::CCDRootFindingMethod::BUCKET_DEPTH_FIRST_SEARCH);
    return {hit,t,ot};
}
int main(int argc,char** argv) {
    if(argc!=6 || fegetround()!=FE_TONEAREST || (_mm_getcsr()&((1<<15)|(1<<6))))return 2;
    std::ifstream data(argv[1],std::ios::binary),ind(argv[2]);
    if(!data||!ind)return 3;
    std::string filter=argv[3],kind=argv[5];study::policy=std::stoi(argv[4]);
    if(study::policy<0 || study::policy>6)return 4;
    std::vector<Query> input;std::array<double,28> x;
    while(data.read(reinterpret_cast<char*>(x.data()),sizeof(x))) {
        Query q;
        for(int i=0;i<8;i++)q.v[i]=Eigen::Map<ticcd::Vector3>(x.data()+3*i);
        q.dt=x[24];q.m=maxima(q.v);q.scene=Eigen::Map<ticcd::Array3>(x.data()+25);
        q.ok=bounded_inputs(q.v)&&std::isfinite(q.dt)&&q.dt>0;
        if(q.ok)q.ok=(parameter_tolerances(q.v,q.dt)>=0x1p-52).all();
        if(q.ok){
            if(filter=="auto")q.err=ticcd::Array3::Constant(-1);
            else if(filter=="paper")q.err=paper_filter(q.m);
            else if(filter=="scene")q.err=paper_filter(q.scene);
            else if(filter=="lin50"||filter=="lin64")q.err=(filter=="lin50"?50.:64.)*0x1p-53*q.m+0x1p-1000;
            else return 5;
        }
        input.push_back(q);
    }
    std::vector<int> ids;for(int i;ind>>i;)ids.push_back(i);
    if(ids.empty() || data.gcount())return 6;
    std::cout<<std::setprecision(17);
    if(kind=="detail"){
        std::cout<<"row,admitted,hit,toi,tol,tests,splits,axis_depth,cap,overflow,zero,fallback,probes,disagree,score_diff,tied\n";
        for(int i:ids){
            auto& q=input.at(i); study::stats={};
            Answer a=q.ok?solve(q):Answer{false,NAN,NAN};
            auto s=study::stats;
            std::cout<<i<<','<<q.ok<<','<<(q.ok?int(a.hit):-1)<<','<<a.toi<<','<<a.tol<<','<<s.tests<<','<<s.splits<<','<<s.depth<<','<<s.cap<<','<<s.overflow<<','<<s.zero<<','<<s.fallback<<','<<s.probes<<','<<s.disagree<<','<<s.score_diff<<','<<s.tied<<'\n';
        }
    }else{
        for(int i:ids)if(!input.at(i).ok)return 7;
        int warm=0;for(int i:ids){(void)solve(input[i]);if(++warm==32)break;}
        std::vector<Answer> answers(ids.size());
        auto start=std::chrono::steady_clock::now();
        for(size_t k=0;k<ids.size();k++)answers[k]=solve(input[ids[k]]);
        auto ns=std::chrono::duration_cast<std::chrono::nanoseconds>(std::chrono::steady_clock::now()-start).count();
        long hits=0;double sum=0;for(auto& a:answers){hits+=a.hit;if(a.hit)sum+=a.toi;}
        std::cout<<ns<<','<<hits<<','<<sum<<'\n';
    }
}
