#include <tight_inclusion/ccd.hpp>
#include <array>
#include <cmath>
#include <iomanip>
#include <iostream>
int main() {
    using ticcd::Vector3;
    const double s=std::ldexp(1.0,-10), d=std::ldexp(1.0,-65);
    const Vector3 a(s,0,0), b(-d,0,0), c(s,s,0);
    const Vector3 p0(-d,0,-s),p1(-d,0,s);
    std::cout<<std::setprecision(17)<<"filter,hit,toi,output_tolerance\n";
    for(bool paper : {false,true}) {
        // All three maxima are <= 1 for this query, so Eq. (5) gives the
        // same constant on every axis. The negative sentinel requests auto.
        ticcd::Array3 err=ticcd::Array3::Constant(paper?6.661338147750939e-15:-1.0);
        double toi,tol;
        bool hit=ticcd::vertexFaceCCD(p0,a,b,c,p1,a,b,c,err,0,toi,1e-6,1,1000000,tol);
        std::cout<<(paper?"paper":"auto")<<','<<hit<<','<<toi<<','<<tol<<'\n';
        if((!paper && (hit||!std::isinf(toi))) || (paper && (!hit||toi<0||toi>0.5)))return 1;
    }
}
