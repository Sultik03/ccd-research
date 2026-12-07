#define main ordinary_entry_point
#include "bench.cpp"
#undef main
int main(int argc,char** argv){
    if(argc!=3)return 2;
    std::ifstream data(argv[1],std::ios::binary),ids(argv[2]);
    std::cout<<std::setprecision(17)<<"row,exp,paper_filter,hit,toi,tol\n";
    for(int i;ids>>i;){
        std::array<double,24> raw;
        data.seekg(i*sizeof(raw));data.read(reinterpret_cast<char*>(raw.data()),sizeof(raw));
        if(!data)return 3;
        for(int exponent:{-16,0,16}){
            double s=std::ldexp(1.0,exponent); std::array<ticcd::Vector3,8> v;
            ticcd::Array3 peak=ticcd::Array3::Zero();
            for(int j=0;j<8;++j){
                v[j]=s*Eigen::Map<ticcd::Vector3>(raw.data()+3*j);
                peak=peak.max(v[j].array().abs());
            }
            for(bool paper:{false,true}){
                ticcd::Array3 err=ticcd::Array3::Constant(-1);
                if(paper)err=6.661338147750939e-15*peak.max(1).cube();
                double toi,tol;
                bool hit=ticcd::vertexFaceCCD(v[0],v[1],v[2],v[3],v[4],v[5],v[6],v[7],err,0,toi,s*1e-6,1,1000000,tol);
                std::cout<<i<<','<<exponent<<','<<paper<<','<<hit<<','<<toi<<','<<tol<<'\n';
            }
        }
    }
}
