#!/usr/bin/env bash
set -euo pipefail
P=$(cd "$(dirname "$0")/.." && pwd); cd "$P"
python3 scripts/meta_build.py
B=${PHASE2:-"$P/../ccd-p2"};W=${WORKSPACE_DATA:-"$P/.."};SPD=${PHASE1_BUILD:-"$W/ccd-final/scratch/native"}/spdlog/libspdlog.a
f=(-std=c++17 -O3 -DNDEBUG -DSPDLOG_COMPILED_LIB -DNOMINMAX -march=native -mavx2 -mno-avx512f -mno-avx512pf -mno-avx512er -mno-avx512cd -fno-fast-math -ffp-contract=off -Ibuild/meta -Isrc -I"$B/src" -I"$B/build/lib/src" -I"$B/build/lib/src/tight_inclusion" -isystem "$W/eigen-3.4.0" -isystem "$W/spdlog/include")
for kind in normal observe;do
    extra=(); if [[ "$kind" = observe ]];then extra=(-DOBSERVE);fi
    g++ "${f[@]}" "${extra[@]}" -c build/meta/finder.cpp -o "build/meta/$kind.o"
    g++ build/experiment.o "$B"/build/{ccd,avx,interval,logger}.o "build/meta/$kind.o" "$SPD" -pthread -o "build/meta/$kind"
done
