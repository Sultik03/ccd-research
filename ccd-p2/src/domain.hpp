#pragma once
#include <tight_inclusion/ccd.hpp>
#include <array>
#include <cmath>
#include <limits>
using Vertices = std::array<ticcd::Vector3,8>;
inline auto maxima(const Vertices& v) {
    ticcd::Array3 m=ticcd::Array3::Zero();
    for(const auto& p:v) m=m.max(p.array().abs());
    return m;
}
inline bool bounded_inputs(const Vertices& v) {
    for(const auto& p:v) for(int k=0;k<3;k++){
        const double a=std::abs(p[k]);
        if(!std::isfinite(a) || a>0x1p128 || (a!=0 && a<0x1p-128)) return false;
    }
    return true;
}
inline auto parameter_tolerances(const Vertices& v,double tol) {
    return ticcd::compute_vertex_face_tolerances(v[0],v[1],v[2],v[3],v[4],v[5],v[6],v[7],tol);
}
inline ticcd::Array3 paper_filter(ticcd::Array3 m) {
    for(int k=0;k<3;k++){
        double a=std::max(1.,m[k]),e=60*0x1p-53;
        for(int n=0;n<3;n++) e=std::nextafter(e*a,std::numeric_limits<double>::infinity());
        m[k]=e;
    }
    return m;
}
