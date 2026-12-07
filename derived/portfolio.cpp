#include <tight_inclusion/ccd.hpp>
#include "experiment.hpp"
#include <array>
#include <chrono>
#include <cstdlib>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <string>
#include <vector>
using Clock=std::chrono::steady_clock;
using expccd::Policy;
struct Input {std::array<ticcd::Vector3,8> v;};
struct Result {bool hit; double toi, tol;};
Result solve(const Input& q,bool bfs,long cap) {
    const auto& v=q.v;
    Result r;
    if (bfs)
        r.hit=ticcd::vertexFaceCCD(v[0],v[1],v[2],v[3],v[4],v[5],v[6],v[7],
            ticcd::Array3::Constant(-1),0,r.toi,1e-6,1,cap,r.tol,false,
            ticcd::CCDRootFindingMethod::BREADTH_FIRST_SEARCH);
    else
        r.hit=ticcd::vertexFaceCCD(v[0],v[1],v[2],v[3],v[4],v[5],v[6],v[7],
            ticcd::Array3::Constant(-1),0,r.toi,1e-6,1,cap,r.tol);
    return r;
}
int main(int argc,char** argv) {
    if (argc<5) return 2;
    std::map<std::string,Policy> modes={{"base",Policy::base},{"bfs",Policy::base},
       {"rt",Policy::rt},{"ru",Policy::ru},{"rv",Policy::rv},{"look",Policy::look},
       {"time2",Policy::time2},{"space2",Policy::space2},{"shadow",Policy::shadow},{"bound",Policy::bound}};
    std::string mode=argv[3];expccd::policy=modes.at(mode);
    bool bfs=mode=="bfs"; long cap=argc>5?std::stol(argv[5]):1000000;
    std::ifstream file(argv[1],std::ios::binary);
    std::vector<Input> inputs;
    std::array<double,24> row;
    while(file.read(reinterpret_cast<char*>(row.data()),sizeof(row))) {
        Input q;
        for(int i=0;i<8;++i) q.v[i]=Eigen::Map<ticcd::Vector3>(row.data()+3*i);
        inputs.push_back(q);
    }
    std::ifstream list(argv[2]);std::vector<int> idx;
    for(int i;list>>i;) {inputs.at(i);idx.push_back(i);}
    if(idx.empty())return 3;
    std::vector<Result> results(idx.size());
    std::vector<expccd::Stats> stats(idx.size());
    std::vector<long> ns(idx.size());
    bool batch=std::string(argv[4])=="batch";
    for(size_t k=0;k<std::min<size_t>(32,idx.size());++k)
        expccd::sink=solve(inputs[idx[k]],bfs,cap).hit;
    std::ifstream f("derived/oracle.dat",std::ios::binary);
    std::vector<unsigned char> actions((std::istreambuf_iterator<char>(f)),{});
    if(actions.size()!=inputs.size())return 7;
    bool apply=std::getenv("ORACLE")!=nullptr;
    Policy available[]={Policy::base,Policy::time2,Policy::space2};
    auto start=Clock::now();
    for(size_t k=0;k<idx.size();++k) {
#ifdef COUNT
        expccd::stats={};
#endif
        expccd::policy=available[apply?actions[idx[k]]:0];
        if(batch) results[k]=solve(inputs[idx[k]],bfs,cap);
        else {
            auto t=Clock::now();
            results[k]=solve(inputs[idx[k]],bfs,cap);
            ns[k]=std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now()-t).count();
        }
#ifdef COUNT
        stats[k]=expccd::stats;
#endif
    }
    auto elapsed=std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now()-start).count();
    std::cout<<std::setprecision(17);
    if(batch) {
        long hits=0;double sum=0;
        for(auto r:results){hits+=r.hit;if(r.hit)sum+=r.toi;}
        std::cout<<elapsed<<','<<hits<<','<<sum<<'\n';return 0;
    }
    std::cout<<"row,hit,toi,tol,ns,nodes,splits,depth,queue,probes,changed,cap,overflow,lower_no,lower_yes\n";
    for(size_t k=0;k<idx.size();++k) {
        auto s=stats[k];auto r=results[k];
        std::cout<<idx[k]<<','<<r.hit<<','<<r.toi<<','<<r.tol<<','<<ns[k]<<','<<s.nodes<<','<<s.splits
          <<','<<s.depth<<','<<s.queue<<','<<s.probes<<','<<s.changed<<','<<s.cap<<','<<s.overflow
          <<','<<s.lower_no<<','<<s.lower_yes<<'\n';
    }
}
