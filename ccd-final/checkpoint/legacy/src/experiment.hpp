#pragma once
#include <tight_inclusion/types.hpp>
namespace expccd {
enum class Policy { base, rt, ru, rv, time2, space2, look, shadow, bound };
inline Policy policy = Policy::base;
struct Stats {
    long nodes=0, splits=0, depth=0, queue=0, probes=0, changed=0, cap=0, overflow=0;
    long lower_no=0, lower_yes=0;
};
inline Stats stats;
inline volatile int sink;
using ticcd::Array3;
#if defined(__GNUC__)
__attribute__((noinline))
#endif
inline int linear(const Array3& ratios, const Array3& range) {
    // Six live features; fixed illustrative weights, no fit or prediction claim.
    Array3 scores;
    scores[0]=0.24*ratios[0]-0.16*ratios[1]+0.09*ratios[2]+0.8*range[0]-0.13*range[1]+0.05*range[2];
    scores[1]=0.07*ratios[0]+0.32*ratios[1]-0.04*ratios[2]+0.2*range[0]+0.46*range[1]-0.38*range[2];
    scores[2]=-0.08*ratios[0]+0.18*ratios[1]+0.21*ratios[2]-0.4*range[0]+0.22*range[1]+0.62*range[2];
    int index; scores.maxCoeff(&index); return index;
}
}
