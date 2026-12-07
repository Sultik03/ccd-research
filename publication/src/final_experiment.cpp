// Driver for the final ML investigation. Derived from ccd-ml/src/experiment.cpp (same input format,
// same domain guard, same per-query paper filter, same solver call).
#include "domain.hpp"
#include "final.hpp"
#include <chrono>
#include <cfenv>
#include <immintrin.h>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <string>
using Clock=std::chrono::steady_clock;
struct Query {Vertices v;ticcd::Array3 err; double dt;bool ok;};
struct Answer {int hit;double toi,tol;};
struct Entry {int id;std::vector<unsigned char> tape;Answer expected;};
static long elapsed(Clock::time_point b){return std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now()-b).count();}
static uint64_t seed_base=0x9e3779b97f4a7c15ull;
static Answer run(const Query& q,int mode,int id){
    ml::event=0;ml::cursor=0;ml::slot=0;ml::tick=0;fin::step=0;fin::row=id;study::policy=mode;
    if(mode==33){uint64_t z=seed_base+uint64_t(id)*0xbf58476d1ce4e5b9ull;z^=z>>31;fin::rng=z|1;}
    if(!q.ok)return {-1,NAN,NAN};
    const auto& v=q.v;double t=INFINITY,tol=0;
    bool hit=ticcd::vertexFaceCCD(v[0],v[1],v[2],v[3],v[4],v[5],v[6],v[7],q.err,0,t,q.dt,1,1000000,tol,false,ticcd::CCDRootFindingMethod::BUCKET_DEPTH_FIRST_SEARCH);
    return {int(hit),t,tol};
}
int main(int argc,char** argv){
    if(argc<7 || fegetround()!=FE_TONEAREST || (_mm_getcsr()&((1<<15)|(1<<6))))return 2;
    std::cout<<std::setprecision(17);
    std::ifstream data(argv[1],std::ios::binary),list(argv[2]);if(!data||!list)return 3;
    int mode=std::stoi(argv[3]),loops=std::stoi(argv[6]);std::string action=argv[4];
    if(argc>7)fin::noise=std::stod(argv[7]);
    if(argc>8)fin::noise_kind=std::stoi(argv[8]);
    int tapesrc=argc>9?std::stoi(argv[9]):10;
    if(argc>10)seed_base+=std::stoull(argv[10]);
    std::string mp=argv[5];
    if(mp!="-"){
        const char* layout=std::getenv("CCD_LAYOUT");
        const char* features=std::getenv("CCD_FEATURES");
        if(!layout || !features) throw std::runtime_error("model layout and feature variant required");
        const std::string form(layout), kind(features);
        if(form=="flat") fin::flat.load(argv[5]);
        else if(form=="pointer") fin::tree.load(argv[5]);
        else throw std::runtime_error("unknown model layout");
        if(kind=="reciprocal") fin::used=60;
        else if(kind=="lite") fin::used=6;
        else if(kind=="F13") fin::used=13;
        else if(kind=="F10") fin::used=10;
        else if(kind=="F7") fin::used=7;
        else throw std::runtime_error("unknown features");
        if(mode==37 && fin::used==60) throw std::runtime_error("no frozen reciprocal feature-only control");
    }
    if(const char* e=std::getenv("FIN_WARM"))fin::warm=std::stoi(e);
    std::vector<Query> queries; std::array<double,28> x;
    while(data.read(reinterpret_cast<char*>(x.data()),sizeof(x))){
        Query q;for(int i=0;i<8;i++)q.v[i]=Eigen::Map<ticcd::Vector3>(x.data()+3*i);
        q.dt=x[24];q.ok=bounded_inputs(q.v)&&std::isfinite(q.dt)&&q.dt>0;
        if(q.ok)q.ok=(parameter_tolerances(q.v,q.dt)>=0x1p-52).all();
        q.err=paper_filter(maxima(q.v));queries.push_back(q);
    }
    std::vector<Entry> ids;std::string line;
    while(std::getline(list,line)){std::istringstream row(line);Entry e{};if(row>>e.id)ids.push_back(e);}
    if(ids.empty()||data.gcount())return 4;
    if(action=="verify"){ // the fast teacher must reproduce the original analytical (B5) decisions exactly
        long n=0,dec=0,bad=0;
        for(auto& e:ids){std::vector<unsigned char> a,b;ml::tape=&a;auto x1=run(queries.at(e.id),10,e.id);ml::tape=&b;auto x2=run(queries.at(e.id),30,e.id);
            n++;dec+=a.size();if(a!=b||x1.hit!=x2.hit||!(x1.toi==x2.toi||(std::isnan(x1.toi)&&std::isnan(x2.toi)))||x1.tol!=x2.tol){bad++;std::cerr<<"mismatch "<<e.id<<"\n";}}
        std::cout<<n<<','<<dec<<','<<bad<<'\n';return bad?9:0;
    }
    if(action=="trace" || action=="state-ids"){
        fin::tracing=true;
        if(action=="trace"){std::cout<<"row,step,base,mask,teacher,choice";for(int i=0;i<fin::nf;i++)std::cout<<",f"<<i;std::cout<<'\n';
        }
        if(action=="state-ids")std::cout<<"row,step\n";
        for(auto& e:ids){
            fin::trace.clear();std::vector<unsigned char> tp;ml::tape=&tp;
            if(mode==11||mode==31||mode==36){std::vector<unsigned char> g;ml::tape=&g;fin::tracing=false;run(queries.at(e.id),tapesrc,e.id);fin::tracing=true;tp=g;ml::tape=&tp;}
            run(queries.at(e.id),mode,e.id);
            for(auto& r:fin::trace){if(action=="state-ids"){std::cout<<r.row<<','<<r.step<<'\n';continue;}std::cout<<r.row<<','<<r.step<<','<<r.base<<','<<r.mask<<','<<r.teacher<<','<<r.choice;for(double v:r.f)std::cout<<','<<v;std::cout<<'\n';}
        }return 0;
    }
    if(mode==11||mode==31||mode==36)for(auto& e:ids){ml::tape=&e.tape;e.expected=run(queries.at(e.id),tapesrc,e.id);}
    if(mode==11||mode==31||mode==36)for(auto& e:ids){ml::tape=&e.tape;auto a=run(queries.at(e.id),mode,e.id);
        if(a.hit!=e.expected.hit||a.toi!=e.expected.toi||a.tol!=e.expected.tol||ml::cursor!=e.tape.size())throw std::runtime_error("tape mismatch");}
    if(action=="detail"){
        std::cout<<"row,hit,toi,tol,tests,splits,depth,cap,overflow,eligible,changed,tape\n";
        for(auto& e:ids){
            study::stats={};ml::opportunities=ml::deviations=0;std::vector<unsigned char> scratch;ml::tape=(mode==11||mode==31||mode==36)?&e.tape:&scratch;
            auto a=run(queries.at(e.id),mode,e.id);auto s=study::stats;
            std::cout<<e.id<<','<<a.hit<<','<<a.toi<<','<<a.tol<<','<<s.tests<<','<<s.splits<<','<<s.depth<<','<<s.cap<<','<<s.overflow<<','<<ml::opportunities<<','<<ml::deviations<<','<<e.tape.size()<<'\n';
        }return 0;
    }
    if(action!="batch")return 6;
    std::vector<unsigned char> scratch;
    auto bind=[&](Entry& e){if(mode==11||mode==31||mode==36)ml::tape=&e.tape;else{scratch.clear();ml::tape=(mode==30||mode==33)?&scratch:nullptr;}};
    for(size_t i=0;i<std::min<size_t>(32,ids.size());i++){bind(ids[i]);run(queries.at(ids[i].id),mode,ids[i].id);}
    long hits=0,bytes=0;double sum=0;for(auto& e:ids)bytes+=e.tape.size();
    auto start=Clock::now();
    for(int k=0;k<loops;k++)for(auto& e:ids){bind(e);auto a=run(queries[e.id],mode,e.id);hits+=a.hit;if(a.hit)sum+=a.toi;}
    std::cout<<elapsed(start)<<','<<hits<<','<<sum<<','<<bytes<<','<<fin::sink<<'\n';
}
