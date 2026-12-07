#!/usr/bin/env bash
# Reproduce every result in this bundle. Usage: bash build_and_run.sh [workdir]
# Needs: git, cmake >= 3.18, a C++17 compiler (tested GCC 13.3), python3 >= 3.8 (stdlib only), internet for CPM.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
WORK="${1:-$PWD/ccd-repro}"
TI_COMMIT=6f84001a790a9d3362b7c13d410037140d83fa2c
mkdir -p "$WORK" && cd "$WORK"
if [ ! -d tight-inclusion ]; then
  git init -q tight-inclusion
  git -C tight-inclusion remote add origin https://github.com/Continuous-Collision-Detection/Tight-Inclusion
fi
git -C tight-inclusion fetch -q --depth 1 origin "$TI_COMMIT"
git -C tight-inclusion checkout -q "$TI_COMMIT"
cmake -S tight-inclusion -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j"$(nproc)" --target tight_inclusion
EIGEN=$(grep -E '^CPM_PACKAGE_eigen_SOURCE_DIR' build/CMakeCache.txt | cut -d= -f2)
SPDLOG=$(grep -E '^CPM_PACKAGE_spdlog_SOURCE_DIR' build/CMakeCache.txt | cut -d= -f2)
SPDLOG_LIB=$(find build -name 'libspdlog*.a' | head -1)
mkdir -p out
g++ -O3 -std=c++17 -DNDEBUG -DNOMINMAX -DSPDLOG_COMPILED_LIB \
  -Itight-inclusion/src -isystem "$EIGEN" -isystem "$SPDLOG/include" \
  "$HERE/cex.cpp" build/libtight_inclusion.a "$SPDLOG_LIB" -o out/cex
./out/cex | tee out/cex.txt
python3 -I "$HERE/fixture_scale.py" | tee out/fixture_scale.txt
python3 -I "$HERE/errsim.py" 1 20000 | tee out/errsim_seed1_N20000.txt
python3 -I "$HERE/midpoint_check.py" | tail -1 | tee out/midpoint_check.txt
python3 -I "$HERE/vf_error_poly.py" | tee out/vf_error_poly.txt
# FMA check on the object that evaluates corner values (function_vf/function_ee)
OBJ=$(find build -path '*avx.cpp.o' | head -1)
echo "FMA instructions in avx.cpp.o: $(objdump -d "$OBJ" | grep -cE 'vfn?m(add|sub)' || true)" | tee out/fma_check.txt
