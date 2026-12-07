#include <random>
#include "domain.hpp"
#include "learning.hpp"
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
struct Entry {int id,repeat;std::vector<unsigned char> tape;Answer expected;};
long elapsed(Clock::time_point begin){return std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now()-begin).count();}
Answer run(const Query& q,int mode){
    ml::event=0;ml::cursor=0;ml::slot=0;ml::tick=0;study::policy=mode;
    if(!q.ok)return {-1,NAN,NAN};
    const auto& v=q.v;double t=INFINITY,tol=0;
    bool hit=ticcd::vertexFaceCCD(v[0],v[1],v[2],v[3],v[4],v[5],v[6],v[7],q.err,0,t,q.dt,1,1000000,tol,false,ticcd::CCDRootFindingMethod::BUCKET_DEPTH_FIRST_SEARCH);
    return {int(hit),t,tol};
}
void labels(int id,const Query& q,bool aggregate,int splits){
    std::mt19937 rng(50761u+static_cast<unsigned>(id));
    ml::entries=std::min(ml::gate,splits);
    for(int i=0;i<ml::entries;i++){
        int lo=i*splits/ml::entries, hi=(i+1)*splits/ml::entries-1;
        ml::sampled[i]=std::uniform_int_distribution<int>(lo,hi)(rng);
    }
    study::stats={};
    const auto def=run(q,aggregate?14:13);
    int n=ml::event;if(n!=ml::entries || ml::tick!=splits)throw std::runtime_error("trace length mismatch");auto states=ml::states;
    for(int e=0;e<n;e++){
        const auto& s=states[e];
        std::cout<<id<<','<<ml::sampled[e]<<','<<s.base<<','<<s.mask<<','<<s.smear<<','<<s.look<<','<<s.teacher;
        for(double v:s.f)std::cout<<','<<v;
        for(int a=0;a<3;a++){
            if(!(s.mask&(1<<a))){std::cout<<",-1,-1,nan,nan,-1";continue;}
            ml::target=ml::sampled[e];ml::forced=a;study::stats={};const auto out=run(q,aggregate?15:9);
            std::cout<<','<<study::stats.tests<<','<<out.hit<<','<<out.toi<<','<<out.tol<<','<<(study::stats.cap+study::stats.overflow);
            if(!aggregate && a==s.base && (out.hit!=def.hit || out.toi!=def.toi || out.tol!=def.tol))throw std::runtime_error("counterfactual mismatch");
        }
        std::cout<<'\n';
    }
}
int main(int argc,char** argv){
    if(argc!=7 || fegetround()!=FE_TONEAREST || (_mm_getcsr()&((1<<15)|(1<<6))))return 2;
    std::cout<<std::setprecision(17);
    std::ifstream data(argv[1],std::ios::binary),list(argv[2]);if(!data||!list)return 3;
    int mode=std::stoi(argv[3]),loops=std::stoi(argv[6]);std::string action=argv[4];
    if(std::string(argv[5])!="-")ml::model.load(argv[5]);
    std::vector<Query> queries; std::array<double,28> x;
    while(data.read(reinterpret_cast<char*>(x.data()),sizeof(x))){
        Query q;for(int i=0;i<8;i++)q.v[i]=Eigen::Map<ticcd::Vector3>(x.data()+3*i);
        q.dt=x[24];q.ok=bounded_inputs(q.v)&&std::isfinite(q.dt)&&q.dt>0;
        if(q.ok)q.ok=(parameter_tolerances(q.v,q.dt)>=0x1p-52).all();
        q.err=paper_filter(maxima(q.v));queries.push_back(q);
    }
    std::vector<Entry> ids;std::string line;
    while(std::getline(list,line)){std::istringstream row(line);Entry entry{};entry.repeat=1;if(row>>entry.id){int repeat;if(row>>repeat)entry.repeat=repeat;ids.push_back(entry);}}
    if(ids.empty()||data.gcount())return 4;
    if(action=="labels" || action=="aggregate"){
        std::cout<<"row,event,base,mask,smear,look,teacher";for(int i=0;i<ml::nf;i++)std::cout<<",f"<<i;
        for(int a=0;a<3;a++)for(auto key:{"cost","hit","toi","tol","exit"})std::cout<<','<<key<<a;std::cout<<'\n';
        for(auto& e:ids)labels(e.id,queries.at(e.id),action=="aggregate",e.repeat);return 0;
    }
    if(action=="micro"){
        std::vector<ml::State> states;
        for(auto& e:ids){
            ml::entries=std::min(ml::gate,e.repeat);
            for(int i=0;i<ml::entries;i++)ml::sampled[i]=(2*i+1)*e.repeat/(2*ml::entries);
            run(queries.at(e.id),13);states.insert(states.end(),ml::states.begin(),ml::states.begin()+ml::event);}
        if(states.empty())return 7;
        for(int rep=0;rep<8;rep++)for(int delta=0;delta<4;delta++){
            int job=(delta+rep)%4;double sum=0;auto start=Clock::now();
            for(int r=0;r<loops;r++)for(const auto& s:states){
                if(job==0){asm volatile("" : : "g"(&s) : "memory");sum+=s.f[0];}
                else if(job==1){auto f=ml::features(s.w,s.t,s.c,int(s.f[6]*7+.5),ml::model.n);asm volatile("" : : "g"(&f) : "memory");sum+=f[0];}
                else if(job==2){sum+=ml::model.choose(s.f,s.mask,s.base);}
                else{auto f=ml::features(s.w,s.t,s.c,int(s.f[6]*7+.5),ml::model.n);sum+=ml::model.choose(f,s.mask,s.base);}
            }
            std::cout<<rep<<','<<job<<','<<elapsed(start)<<','<<states.size()*loops<<','<<sum<<'\n';
        }return 0;
    }
    if(mode==11)for(auto& e:ids){ml::tape=&e.tape;e.expected=run(queries.at(e.id),10);}
    for(auto& e:ids){
        if(mode==11){
            ml::tape=&e.tape;auto actual=run(queries.at(e.id),11);
            if(actual.hit!=e.expected.hit || actual.toi!=e.expected.toi || actual.tol!=e.expected.tol || ml::cursor!=e.tape.size())throw std::runtime_error("tape mismatch");
        }
    }
    if(mode>=20 && mode<=22){ml::target=0;ml::forced=mode-20;mode=9;}
    if(action=="detail"){
        std::cout<<"row,hit,toi,tol,tests,splits,depth,cap,overflow,eligible,changed\n";
        for(auto& e:ids){
            study::stats={};ml::opportunities=ml::deviations=0;ml::tape=&e.tape;
            auto a=run(queries.at(e.id),mode);auto s=study::stats;
            std::cout<<e.id<<','<<a.hit<<','<<a.toi<<','<<a.tol<<','<<s.tests<<','<<s.splits<<','<<s.depth<<','<<s.cap<<','<<s.overflow<<','<<ml::opportunities<<','<<ml::deviations<<'\n';
        }return 0;
    }
    for(size_t i=0;i<std::min<size_t>(32,ids.size());i++){ml::tape=&ids[i].tape;run(queries.at(ids[i].id),mode);}
    long hits=0;double sum=0;
    if(action=="per"){
        for(const auto& e:ids){
            const auto& q=queries.at(e.id);auto start=Clock::now();Answer a{};double checksum=0;
            for(int k=0;k<e.repeat;k++){a=run(q,mode);checksum+=a.hit?a.toi:0;}
            long ns=elapsed(start);std::cout<<e.id<<','<<ns<<','<<e.repeat<<','<<a.hit<<','<<a.toi<<','<<a.tol<<','<<checksum<<'\n';
        }return 0;
    }
    if(action!="batch")return 6;
    long bytes=0;for(auto& e:ids)bytes+=e.tape.size();
    auto start=Clock::now();
    for(int k=0;k<loops;k++)for(auto& e:ids){
        ml::tape=&e.tape;auto a=run(queries[e.id],mode);hits+=a.hit;if(a.hit)sum+=a.toi;
    }
    std::cout<<elapsed(start)<<','<<hits<<','<<sum<<','<<bytes<<'\n';
}
