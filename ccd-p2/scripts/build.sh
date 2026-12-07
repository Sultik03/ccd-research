#!/usr/bin/env bash
set -euo pipefail
P=$(cd "$(dirname "$0")/.." && pwd)
W=${WORKSPACE_DATA:-$(dirname "$P")}
cd "$P"
TI="$W/Tight-Inclusion"
test "$(git -C "$TI" rev-parse HEAD)" = 6f84001a790a9d3362b7c13d410037140d83fa2c
git -C "$TI" diff --quiet HEAD --
mkdir -p build/lib
git -C "$TI" archive HEAD | tar -x -C build/lib
cp "$TI/src/tight_inclusion/config.hpp" build/lib/src/tight_inclusion/config.hpp
INC=(-Ibuild/lib/src -isystem "$W/eigen-3.4.0" -isystem "$W/spdlog/include" -Isrc)
F=(-std=c++17 -DNDEBUG -DSPDLOG_COMPILED_LIB -DNOMINMAX -O3 -march=native -mavx2 -mno-avx512f -mno-avx512pf -mno-avx512er -mno-avx512cd -fno-fast-math -ffp-contract=off)
S=build/lib/src/tight_inclusion
for u in interval ccd avx logger interval_root_finder; do
    g++ "${F[@]}" "${INC[@]}" -c "$S/$u.cpp" -o "build/$u.o"
done
cp build/interval_root_finder.o build/pristine.o
python3 scripts/patch.py "$S/interval_root_finder.cpp"
for kind in normal observe; do
    flags=()
    if [[ $kind == observe ]]; then flags=(-DOBSERVE); fi
    g++ "${F[@]}" "${INC[@]}" "${flags[@]}" -c "$S/interval_root_finder.cpp" -o "build/$kind.o"
done
