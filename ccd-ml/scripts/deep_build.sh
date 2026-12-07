#!/usr/bin/env bash
set -euo pipefail
P=$(cd "$(dirname "$0")/.." && pwd);cd "$P"
python3 scripts/deep_build.py
B=${PHASE2:-"$P/../ccd-p2"}; W=${WORKSPACE_DATA:-"$P/.."}
SPD=${PHASE1_BUILD:-"$W/ccd-final/scratch/native"}/spdlog/libspdlog.a
flags=(-std=c++17 -O3 -DNDEBUG -DSPDLOG_COMPILED_LIB -DNOMINMAX -march=native -mavx2 -mno-avx512f -mno-avx512pf -mno-avx512er -mno-avx512cd -fno-fast-math -ffp-contract=off -Ibuild/deep -I"$B/src" -I"$B/build/lib/src" -I"$B/build/lib/src/tight_inclusion" -isystem "$W/eigen-3.4.0" -isystem "$W/spdlog/include")
g++ "${flags[@]}" -c build/deep/experiment.cpp -o build/deep/experiment.o
for kind in normal observe;do
  extra=()
  if [[ "$kind" = observe ]];then extra=(-DOBSERVE);fi
  g++ "${flags[@]}" "${extra[@]}" -c build/deep/finder.cpp -o "build/deep/$kind.o"
  g++ build/deep/experiment.o "$B"/build/{ccd,avx,interval,logger}.o "build/deep/$kind.o" "$SPD" -pthread -o "build/deep/$kind"
done
