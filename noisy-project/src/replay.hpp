#pragma once
#include <vector>
namespace expccd {
inline std::vector<unsigned char>* trace=nullptr;
inline size_t cursor=0;
inline bool playback=false;
}

#include <random>
namespace expccd {inline unsigned trust=100; inline std::mt19937 draw;}
