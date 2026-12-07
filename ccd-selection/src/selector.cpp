// The same compiled kernel wrappers, feature functions and input format as the primary driver.
#define CCD_KERNELS_ONLY
#include "bench.cpp"
int main(int argc,char** argv){
    if(argc!=6)return 2;
    auto queries=load();std::ifstream list(argv[1]);std::vector<int> ids;
    for(int i;list>>i;)ids.push_back(i);
    std::ifstream a(argv[2],std::ios::binary);std::vector<unsigned char> actions(queries.size());
    a.read(reinterpret_cast<char*>(actions.data()),actions.size());if(!a)return 3;
    std::string method=argv[3];int passes=std::stoi(argv[4]);int rep=std::stoi(argv[5]);
    // Warm each traversal on the same mix of inexpensive simulation EE and VF calls.
    volatile int warm=0;
    for(int j=0;j<64;++j)for(int i:{j,j+1000})for(int m:{0,1})warm+=solve(queries[i],m).hit;
    long hits=0;double tsum=0;
    auto start=Clock::now();
    for(int pass=0;pass<passes;++pass)for(int id:ids){
        const auto& q=queries[id];int m=0;
        if(method=="dfs")m=1;
        else if(method=="oracle")m=actions[id];
        else if(method=="angular"){
            m=1;
            if(!q.vf){
                const V e=q.p[1]-q.p[0],f=q.p[3]-q.p[2];
                double product=e.squaredNorm()*f.squaredNorm();
                if(product>0 && e.cross(f).squaredNorm()<=std::numeric_limits<double>::epsilon()*product)m=0;
            }
        }else if(method!="bfs")return 4;
        auto r=solve(q,m);hits+=r.hit;if(std::isfinite(r.toi))tsum+=r.toi;
    }
    auto end=Clock::now();std::cout<<std::setprecision(17)<<rep<<','<<method<<','<<ids.size()<<','<<passes<<','<<ns(start,end)<<','<<hits<<','<<tsum<<'\n';
}
