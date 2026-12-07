#!/usr/bin/env bash
set -eu
P=$(cd "$(dirname "$0")/.." && pwd)
W=${WORKSPACE_DATA:-$(dirname "$P")}
cd "$P"
R=incoming/claude_review
TI="$W/Tight-Inclusion"
NATIVE=${PHASE1_BUILD:-$W/ccd-final/scratch/native}
SPD="$NATIVE/spdlog/libspdlog.a"
I=(-std=c++17 -mavx2 -I"$TI/src" -I"$W/eigen-3.4.0" -I"$W/spdlog/include")
mkdir -p build/target
python3 -I "$R/scripts/error_bound_check.py" > results/bounds-recomputed.txt
cmp results/bounds-recomputed.txt "$R/results/error_bound_check.txt"
g++ "${I[@]}" -O2 -g -DNDEBUG -fsanitize=undefined -fno-sanitize-recover=undefined src/precision.cpp "$TI/src/tight_inclusion/interval.cpp" -o build/target/precision
build/target/precision safe >results/precision-safe.txt
set +e
build/target/precision deep >results/precision-deep.txt 2>&1
code=$?
set -e
test "$code" -ne 0
grep 'shift exponent 64' results/precision-deep.txt
if ! test -d build/target/rational-cpp/.git; then git clone -q https://github.com/zfergus/rational-cpp build/target/rational-cpp; fi
git -C build/target/rational-cpp checkout -q 1e91438315389db5987732f464c36614b31bcadf
# Build the debug rational path in isolation. The upstream floating library stays untouched.
git -C "$TI" archive HEAD | tar -x -C build/target --exclude='.github'
sed 's@/\* #undef TIGHT_INCLUSION_WITH_RATIONAL \*/@#define TIGHT_INCLUSION_WITH_RATIONAL@' "$TI/src/tight_inclusion/config.hpp" >build/target/src/tight_inclusion/config.hpp
C=(-O3 -DNDEBUG -std=c++17 -mavx2 -Ibuild/target/src -Ibuild/target/rational-cpp/src -I"$W/eigen-3.4.0" -I"$W/spdlog/include")
g++ "${C[@]}" -c build/target/rational-cpp/src/rational/rational.cpp -o build/target/rat.o
for f in ccd interval_root_finder; do g++ "${C[@]}" -c "build/target/src/tight_inclusion/rational/$f.cpp" -o "build/target/r-$f.o"; done
if g++ "${C[@]}" "$R/tests/ms_check.cpp" build/target/{rat,r-ccd,r-interval_root_finder}.o "$NATIVE/ti/libtight_inclusion.a" "$SPD" -lgmp -pthread -o build/target/no-shim >provenance/rational-without-shim.log 2>&1; then
    echo "Unpatched rational link unexpectedly succeeded" >&2
else
    grep -q 'undefined reference' provenance/rational-without-shim.log
fi
g++ "${C[@]}" "$R/tests/ms_check.cpp" "$R/tests/rational_link_fix.cpp" build/target/{rat,r-ccd,r-interval_root_finder}.o "$NATIVE/ti/libtight_inclusion.a" "$SPD" -lgmp -pthread -o build/target/ms
build/target/ms >results/rational-gap.txt
