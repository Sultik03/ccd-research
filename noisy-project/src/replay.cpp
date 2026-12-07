// Includes the exact same solver wrapper and query representation as bench.
#define main ordinary_entry_point
#include "bench.cpp"
#undef main
#include "replay.hpp"
#include <random>
#include <algorithm>
int main(int argc,char** argv) {
    if(argc!=5)return 2; expccd::trust=std::stoul(argv[4]);
    std::ifstream file(argv[1],std::ios::binary);
    std::vector<Input> all;
    std::array<double,24> row;
    while(file.read(reinterpret_cast<char*>(row.data()),sizeof(row))) {
        Input q;
        for(int i=0;i<8;++i)q.v[i]=Eigen::Map<ticcd::Vector3>(row.data()+3*i);
        all.push_back(q);
    }
    std::ifstream ids(argv[2]);
    std::vector<int> order;
    for(int i;ids>>i;) order.push_back(i);
    std::vector<std::vector<unsigned char>> traces(all.size());
    std::vector<Result> reference(all.size());
    for(int i:order) {
        expccd::policy=Policy::look; expccd::trace=&traces[i]; expccd::draw.seed(60121+i);
        reference[i]=solve(all[i],false,1000000);
    }
    expccd::playback=true;
    std::ofstream out(argv[3]);
    out<<"round,mode,queries,ns,decisions\n";
    std::mt19937 rng(44027);
    for(int rep=0;rep<8;++rep) {
        std::shuffle(order.begin(),order.end(),rng);
        std::array<int,3> modes={0,1,2};std::shuffle(modes.begin(),modes.end(),rng);
        for(int mode:modes) {
            std::vector<Result> results(order.size());
            std::vector<size_t> consumed(order.size());
            expccd::policy=mode==2?Policy::shadow:Policy::base;
            long total=0;
            auto start=Clock::now();
            for(size_t k=0;k<order.size();++k) {
                int i=order[k];
                expccd::trace=mode?&traces[i]:nullptr;expccd::cursor=0;
                results[k]=solve(all[i],false,1000000);
                consumed[k]=expccd::cursor;
            }
            auto ns=std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now()-start).count();
            for(size_t k=0;k<order.size();++k) {
                int i=order[k];auto r=results[k];auto target=reference[i];
                if (mode && (r.hit!=target.hit || r.toi!=target.toi || r.tol!=target.tol || consumed[k]!=traces[i].size())) return 4;
                total+=consumed[k];expccd::sink=r.hit;
            }
            out<<rep<<','<<mode<<','<<order.size()<<','<<ns<<','<<total<<'\n';out.flush();
        }
    }
}
