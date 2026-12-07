#!/usr/bin/env bash
set -euo pipefail
kit=$(cd "$(dirname "$0")" && pwd)
cmake_bin=${CMAKE_BIN:-cmake}
python3 "$kit/variant.py"
for mode in original count policy; do
    ti="$PWD/Tight-Inclusion"; exp=ORIGINAL
    if [[ $mode != original ]]; then ti="$PWD/variant-src"; exp=POLICIES; fi
    if [[ $mode == count ]]; then exp=COUNT; fi
    "$cmake_bin" -S "$kit" -B "build-$mode" -DCMAKE_BUILD_TYPE=Release \
       -DEIGEN_SRC="$PWD/eigen-3.4.0" -DSPDLOG_SRC="$PWD/spdlog" -DTI_SRC="$ti" \
       -DEXPERIMENT="$exp" -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
    "$cmake_bin" --build "build-$mode" -j2 --target bench
done
