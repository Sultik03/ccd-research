#!/usr/bin/env bash
# Arguments: writable clean Tight-Inclusion checkout, Eigen source, spdlog source, build directory, output directory.
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd)
ti=$(realpath "$1")
eigen=$(realpath "$2")
logsrc=$(realpath "$3")
build=$(realpath -m "$4")
out=$(realpath -m "$5")
pin=6f84001a790a9d3362b7c13d410037140d83fa2c
test "$(git -C "$ti" rev-parse HEAD)" = "$pin"
git -C "$ti" diff --quiet HEAD --
test "$(git -C "$logsrc" rev-parse HEAD)" = ad0e89cbfb4d0c1ce4d097e134eb7be67baebb36
mkdir -p "$out"
cmake -S "$here/scripts/native" -B "$build" -DCMAKE_BUILD_TYPE=Release -DTI_SRC="$ti" -DEIGEN_SRC="$eigen" -DSPDLOG_SRC="$logsrc" -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
cmake --build "$build" --target tight_inclusion -j2
g++ -O3 -std=c++17 -DNDEBUG -DNOMINMAX -DSPDLOG_COMPILED_LIB -I"$ti/src" -isystem "$eigen" -isystem "$logsrc/include" "$here/methodology/cex.cpp" "$build/ti/libtight_inclusion.a" "$build/spdlog/libspdlog.a" -pthread -o "$build/cex"
"$build/cex" >"$out/cex.txt"
python3 -I "$here/methodology/fixture_scale.py" >"$out/fixture_scale.txt"
python3 -I "$here/methodology/errsim.py" 1 20000 >"$out/errsim_seed1_N20000.txt"
python3 -I "$here/methodology/midpoint_check.py" >"$out/midpoint_check.txt"
python3 -I "$here/methodology/vf_error_poly.py" >"$out/vf_error_poly.txt"
python3 "$here/scripts/check_numerics.py" "$build" "$out"
