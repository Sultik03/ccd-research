#!/usr/bin/env bash
set -eu
P=$(cd "$(dirname "$0")/.." && pwd);cd "$P"
W=${WORKSPACE_DATA:-$(dirname "$P")}
F=(-std=c++17 -O3 -DNDEBUG -DSPDLOG_COMPILED_LIB -DNOMINMAX -march=native -mavx2 -mno-avx512f -mno-avx512pf -mno-avx512er -mno-avx512cd -fno-fast-math -ffp-contract=off -Isrc -Ibuild/lib/src -isystem "$W/eigen-3.4.0" -isystem "$W/spdlog/include")
NATIVE=${PHASE1_BUILD:-$W/ccd-final/scratch/native}
SPD="$NATIVE/spdlog/libspdlog.a"
g++ "${F[@]}" -c src/runner.cpp -o build/runner.o
for kind in pristine normal observe; do
    g++ build/{runner,ccd,avx,interval,logger}.o "build/$kind.o" "$SPD" -pthread -o "build/run-$kind"
done
g++ build/runner.o "$NATIVE/ti/libtight_inclusion.a" "$SPD" -pthread -o build/run-defaultflags
