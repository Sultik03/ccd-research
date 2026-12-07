#include "experiment.hpp"
#include <tight_inclusion/ccd.hpp>
#include <array>
#include <vector>
#include <chrono>
#include <fstream>
#include <iostream>
#include <random>
#include <algorithm>
struct Features { ticcd::Array3 tol,range,ratio; };
int main(int argc,char** argv) {
    if(argc!=2)return 1;
    std::ifstream file(argv[1],std::ios::binary);
    std::array<double,24> row;std::vector<Features> features;
    while(file.read(reinterpret_cast<char*>(row.data()),sizeof(row))) {
        std::array<ticcd::Vector3,8> v;for(int i=0;i<8;++i)v[i]=Eigen::Map<ticcd::Vector3>(row.data()+3*i);
        Features f;f.tol=ticcd::compute_vertex_face_tolerances(v[0],v[1],v[2],v[3],v[4],v[5],v[6],v[7]);
        ticcd::Vector3 hi=ticcd::Vector3::Constant(-INFINITY),lo=-hi;
        for(int k:{0,4})for(int u:{0,1})for(int w:{0,1}){
            ticcd::Vector3 residual=v[k]-v[k+1]-u*(v[k+2]-v[k+1])-w*(v[k+3]-v[k+1]);
            hi=hi.cwiseMax(residual);lo=lo.cwiseMin(residual);
        }
        f.range=(hi-lo).array();f.ratio=1.0/f.tol;features.push_back(f);
    }
    std::mt19937 gen(2291);
    std::cout<<"round,mode,calls,ns,checksum\n";
    for(int rep=0;rep<10;++rep){
        std::shuffle(features.begin(),features.end(),gen);
        std::array<int,3> modes={0,1,2};std::shuffle(modes.begin(),modes.end(),gen);
        for(int m:modes){
            long sum=0;auto start=std::chrono::steady_clock::now();
            for(int pass=0;pass<128;++pass)for(const auto& f:features) {
                if(m==0)sum+=f.range[0]>f.range[1];
                else if(m==1)sum+=expccd::linear(f.ratio,f.range);
                else sum+=expccd::linear(1.0/f.tol,f.range);
            }
            long ns=std::chrono::duration_cast<std::chrono::nanoseconds>(std::chrono::steady_clock::now()-start).count();
            std::cout<<rep<<','<<m<<','<<128*features.size()<<','<<ns<<','<<sum<<'\n';
        }
    }
}
