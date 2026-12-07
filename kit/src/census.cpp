#include "experiment.hpp"
#include <tight_inclusion/ccd.hpp>
#include <gmpxx.h>
#include <array>
#include <iostream>
#include <sstream>
#include <string>
#include <iomanip>
int main() {
    std::ios::sync_with_stdio(false);
    std::string line;
    std::array<ticcd::Vector3,8> v;
    int pos=0;
    mpq_class exact,roundtrip;
    std::cout<<std::setprecision(17);
    while(std::getline(std::cin,line)){
        std::istringstream is(line);std::string num,den;
        for(int i=0;i<3;++i){
            if(!std::getline(is,num,',') || !std::getline(is,den,','))return 3;
            if(mpz_set_str(mpq_numref(exact.get_mpq_t()),num.c_str(),10) ||
               mpz_set_str(mpq_denref(exact.get_mpq_t()),den.c_str(),10))return 4;
            exact.canonicalize();
            double d=exact.get_d();roundtrip=d;
            if(roundtrip!=exact)return 5; // Reject any loss instead of truncating.
            v[pos][i]=d;
        }
        if(++pos<8)continue;
        pos=0; expccd::stats={};
        double toi,tol;
        bool hit=ticcd::vertexFaceCCD(v[0],v[1],v[2],v[3],v[4],v[5],v[6],v[7],
            ticcd::Array3::Constant(-1),0,toi,1e-6,1,1000000,tol);
        auto st=expccd::stats;
        std::cout<<hit<<','<<toi<<','<<tol<<','<<st.nodes<<','<<st.splits<<','<<st.depth
                 <<','<<st.queue<<','<<st.cap<<','<<st.overflow<<'\n';
    }
    return pos==0?0:6;
}
