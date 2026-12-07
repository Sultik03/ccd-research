#include <tight_inclusion/interval.hpp>
#include <cstdio>
#include <cstring>
int main(int argc,char** argv) {
    if(argc!=2) return 2;
    ticcd::Interval x({0,0},{1,0});
    int n=std::strcmp(argv[1],"safe")==0 ? 52 : 64;
    for(int i=0;i<n;i++) x=x.bisect().first;
    std::printf("depth=%d upper=%.17g denominator=%llu\n",n,x.upper.value(),
       static_cast<unsigned long long>(x.upper.denominator()));
}
