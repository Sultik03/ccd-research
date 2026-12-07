#!/usr/bin/env bash
# Provide the earlier pristine and observed binaries required for historical field checks.
set -euo pipefail
pub=$(cd "$(dirname "$0")/.." && pwd); repo=$(dirname "$pub")
out=$(realpath "${1:?release build directory required}"); ml="$out/ccd-ml"; p2="$out/ccd-p2"; final="$out/final"
flags=(-std=c++17 -O3 -DNDEBUG -DSPDLOG_COMPILED_LIB -DNOMINMAX -march=native -mavx2 -mno-avx512f -mno-avx512pf -mno-avx512er -mno-avx512cd -fno-fast-math -ffp-contract=off -I"$ml/build" -I"$ml/src" -I"$p2/src" -I"$p2/build/lib/src" -I"$p2/build/lib/src/tight_inclusion" -isystem "$out/eigen-3.4.0" -isystem "$out/spdlog/include")
g++ "${flags[@]}" -c "$ml/src/experiment.cpp" -o "$ml/build/driver.o"
for kind in observe pristine; do
  if [[ $kind == observe ]]; then finder="$ml/build/finder.cpp"; extra=(-DOBSERVE); else finder="$repo/third_party/Tight-Inclusion/src/tight_inclusion/interval_root_finder.cpp"; extra=(); fi
  g++ "${flags[@]}" "${extra[@]}" -c "$finder" -o "$ml/build/$kind.o"
  g++ "$ml/build/driver.o" "$ml/build/$kind.o" "$final"/{ccd,avx,interval,logger}.o "$out/spd-build/libspdlog.a" -pthread -o "$ml/build/$kind"
done
