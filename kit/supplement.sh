#!/usr/bin/env bash
set -euo pipefail
kit=$(cd "$(dirname "$0")" && pwd)
flags=(-std=c++17 -O3 -DNDEBUG -march=native -mavx2 -mno-avx512f -mno-avx512pf -mno-avx512er -mno-avx512cd -I"$kit/src" -ITight-Inclusion/src -Ieigen-3.4.0)
libs=(build-original/ti/libtight_inclusion.a build-original/spdlog/libspdlog.a -pthread)
for exe in micro scales; do
    g++ "${flags[@]}" "$kit/src/$exe.cpp" "${libs[@]}" -o "$exe"
done
