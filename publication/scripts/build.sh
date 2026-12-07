#!/usr/bin/env bash
# Build from versioned sources. Never read old solver objects or write into the release.
set -euo pipefail
pub=$(cd "$(dirname "$0")/.." && pwd)
repo=$(dirname "$pub")
out=$(realpath -m "${1:?external empty build directory required}")
case "$out/" in "$repo/"*) echo "Use an external build directory" >&2; exit 2;; esac
mkdir -p "$out"
[ -z "$(ls -A "$out")" ] || { echo "Build directory must be empty" >&2; exit 2; }
eigen=8586084f71f9bde545ee7fa6d00288b264a2b7ac3607b974e54d13e7162c1c72
spd=ad0e89cbfb4d0c1ce4d097e134eb7be67baebb36
src_archive="${EIGEN_ARCHIVE:-$out/eigen.tar.gz}"
if [[ ! -f "$src_archive" ]]; then curl -fLsS --retry 3 https://gitlab.com/libeigen/eigen/-/archive/3.4.0/eigen-3.4.0.tar.gz -o "$src_archive"; fi
echo "$eigen  $src_archive" | sha256sum -c -
tar xzf "$src_archive" -C "$out" eigen-3.4.0/Eigen
git init -q "$out/spdlog"
git -C "$out/spdlog" fetch -q --depth=1 "${SPDLOG_SOURCE:-https://github.com/gabime/spdlog}" "$spd"
git -C "$out/spdlog" checkout -q --detach FETCH_HEAD
test "$(git -C "$out/spdlog" rev-parse HEAD)" = "$spd"
cmake -S "$out/spdlog" -B "$out/spd-build" -DCMAKE_BUILD_TYPE=Release -DSPDLOG_BUILD_EXAMPLE=OFF -DSPDLOG_BUILD_TESTS=OFF
cmake --build "$out/spd-build" --target spdlog -j2
p2="$out/ccd-p2"; ml="$out/ccd-ml"; final="$out/final"
mkdir -p "$p2/build/lib" "$ml/build" "$ml/scripts" "$final"
cp -R "$repo/third_party/Tight-Inclusion/src" "$p2/build/lib/"
cp -R "$repo/ccd-p2/src" "$p2/"
cp -R "$repo/ccd-ml/src" "$ml/"
cp "$repo/ccd-ml/scripts/"{generate.py,deep_build.py} "$ml/scripts/"
ti="$p2/build/lib/src/tight_inclusion"
cp "$pub/config/config.hpp" "$ti/"
flags=(-std=c++17 -O3 -DNDEBUG -DSPDLOG_COMPILED_LIB -DNOMINMAX -march=native -mavx2 -mno-avx512f -mno-avx512pf -mno-avx512er -mno-avx512cd -fno-fast-math -ffp-contract=off -I"$final" -I"$p2/src" -I"$p2/build/lib/src" -I"$ti" -isystem "$out/eigen-3.4.0" -isystem "$out/spdlog/include")
for u in ccd interval avx logger; do g++ "${flags[@]}" -c "$ti/$u.cpp" -o "$final/$u.o"; done
python3 "$repo/ccd-p2/scripts/patch.py" "$ti/interval_root_finder.cpp"
python3 "$ml/scripts/generate.py"
python3 "$ml/scripts/deep_build.py"
cp "$ml/build/deep/learning.hpp" "$final/"
cp "$pub/src/final.hpp" "$final/"
test "$(sed -n 3p "$ml/build/deep/decision.inc")" = "if(policy<=smear)"
{ head -2 "$ml/build/deep/decision.inc"; cat "$pub/src/decision_prefix.inc"; tail -n +3 "$ml/build/deep/decision.inc"; } > "$final/decision.inc"
sed 's/#include "learning.hpp"/#include "final.hpp"/' "$ml/build/deep/finder.cpp" > "$final/finder.cpp"
g++ "${flags[@]}" -c "$pub/src/final_experiment.cpp" -o "$final/driver.o"
for kind in normal observe; do
  extra=(); if [[ $kind == observe ]]; then extra=(-DOBSERVE); fi
  g++ "${flags[@]}" "${extra[@]}" -c "$final/finder.cpp" -o "$final/$kind.o"
  g++ "$final"/{driver,ccd,avx,interval,logger}.o "$final/$kind.o" "$out/spd-build/libspdlog.a" -pthread -o "$final/$kind"
done
bash "$pub/scripts/build_historical.sh" "$out"
