#!/usr/bin/env bash
set -euo pipefail
P=$(cd "$(dirname "$0")/.." && pwd); cd "$P"
B=${PHASE2:-"$P/../ccd-p2"}; W=${WORKSPACE_DATA:-"$P/.."}
SPD=${PHASE1_BUILD:-"$W/ccd-final/scratch/native"}/spdlog/libspdlog.a
mkdir -p build
python3 scripts/generate.py
flags=(-std=c++17 -O3 -DNDEBUG -DSPDLOG_COMPILED_LIB -DNOMINMAX -march=native -mavx2 -mno-avx512f -mno-avx512pf -mno-avx512er -mno-avx512cd -fno-fast-math -ffp-contract=off -Ibuild -Isrc -I"$B/src" -I"$B/build/lib/src" -I"$B/build/lib/src/tight_inclusion" -isystem "$W/eigen-3.4.0" -isystem "$W/spdlog/include")
for kind in normal observe; do
    extra=()
    if [[ "$kind" = observe ]];then extra=(-DOBSERVE);fi
    g++ "${flags[@]}" "${extra[@]}" -c build/finder.cpp -o "build/$kind.o"
done
g++ "${flags[@]}" -c src/experiment.cpp -o build/experiment.o
for kind in normal observe pristine historical; do
    obj="build/$kind.o"
    if [[ "$kind" = pristine ]];then obj="$B/build/pristine.o";fi
    if [[ "$kind" = historical ]];then obj="$B/build/normal.o";fi
    g++ build/experiment.o "$B"/build/{ccd,avx,interval,logger}.o "$obj" "$SPD" -pthread -o "build/$kind"
done
