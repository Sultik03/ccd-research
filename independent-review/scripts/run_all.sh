#!/usr/bin/env bash
# Reproduce every Claude-review experiment (Phase A/B checkpoint, 2026-12-06).
# Usage: bash run_all.sh WORKDIR
# Needs: git, cmake>=3.18, g++ (C++17), python3>=3.8 (stdlib only), libgmp-dev (rational build only), network to github.com.
# Does NOT modify Tight Inclusion sources. The only workaround is tests/rational_link_fix.cpp (missing template
# instantiation in rational-cpp), linked into the rational harnesses only.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"          # claude_review/
WORK="${1:?workdir}"; mkdir -p "$WORK" && cd "$WORK"
TI_COMMIT=6f84001a790a9d3362b7c13d410037140d83fa2c
SQ_COMMIT=4d6cce33477d8d5c666c31c8ea23e1aea97be371   # Sample-Queries revision pinned by CCD-Query-IO efca80c
if [ ! -d tight-inclusion ]; then
  git init -q tight-inclusion
  git -C tight-inclusion remote add origin https://github.com/Continuous-Collision-Detection/Tight-Inclusion
fi
git -C tight-inclusion fetch -q --depth 1 origin "$TI_COMMIT" && git -C tight-inclusion checkout -q "$TI_COMMIT"
if [ ! -d sample-queries ]; then
  git init -q sample-queries
  git -C sample-queries remote add origin https://github.com/Continuous-Collision-Detection/Sample-Queries
fi
git -C sample-queries fetch -q --depth 1 origin "$SQ_COMMIT" && git -C sample-queries checkout -q "$SQ_COMMIT"

cmake -S tight-inclusion -B build -DCMAKE_BUILD_TYPE=Release > build.log
cmake --build build -j"$(nproc)" --target tight_inclusion >> build.log
cmake -S tight-inclusion -B build_rational -DCMAKE_BUILD_TYPE=Release -DTIGHT_INCLUSION_WITH_RATIONAL=ON > build_rational.log
cmake --build build_rational -j"$(nproc)" --target tight_inclusion >> build_rational.log
EIGEN=$(grep -E '^CPM_PACKAGE_eigen_SOURCE_DIR' build/CMakeCache.txt | cut -d= -f2)
SPD=$(grep -E '^CPM_PACKAGE_spdlog_SOURCE_DIR' build/CMakeCache.txt | cut -d= -f2)
RAT=$(grep -E '^CPM_PACKAGE_rational-cpp_SOURCE_DIR' build_rational/CMakeCache.txt | cut -d= -f2)
SPDLIB=build/_deps/spdlog-build/libspdlog.a
CXX="g++ -std=c++17 -DNOMINMAX -DSPDLOG_COMPILED_LIB -Itight-inclusion/src -isystem $EIGEN -isystem $SPD/include"
mkdir -p bin out/filter_runs out/queries
$CXX -O3 -DNDEBUG "$HERE/tests/filter_harness.cpp" build/libtight_inclusion.a $SPDLIB -o bin/filter_harness
$CXX -O3 -DNDEBUG "$HERE/tests/filter_eval_accuracy.cpp" build/libtight_inclusion.a $SPDLIB -o bin/filter_eval_accuracy
S=tight-inclusion/src/tight_inclusion
$CXX -O1 -g -DNDEBUG -fsanitize=undefined $S/avx.cpp $S/ccd.cpp $S/interval.cpp $S/interval_root_finder.cpp $S/logger.cpp \
  "$HERE/tests/filter_harness.cpp" $SPDLIB -o bin/filter_harness_ubsan_ndebug
$CXX -O1 -g -fsanitize=undefined $S/avx.cpp $S/ccd.cpp $S/interval.cpp $S/interval_root_finder.cpp $S/logger.cpp \
  "$HERE/tests/filter_harness.cpp" $SPDLIB -o bin/filter_harness_ubsan_assert
RLIBS="build_rational/libtight_inclusion.a build_rational/_deps/rational-cpp-build/librational_rational.a build_rational/_deps/spdlog-build/libspdlog.a -lgmp"
$CXX -I$RAT/src -O3 -DNDEBUG "$HERE/tests/rational_harness.cpp" "$HERE/tests/rational_link_fix.cpp" $RLIBS -o bin/rational_harness
$CXX -I$RAT/src -O2 -DNDEBUG "$HERE/tests/ms_check.cpp" "$HERE/tests/rational_link_fix.cpp" $RLIBS -o bin/ms_check

python3 -I "$HERE/scripts/gen_queries.py" out/queries
python3 -I "$HERE/scripts/convert_sample_queries.py" sample-queries out/queries/sample_vf.txt > out/sample_vf_census.txt
for f in out/queries/*.txt; do b=$(basename "$f" .txt); ./bin/filter_harness "$f" 1000000 > out/filter_runs/$b.csv; done
for f in out/filter_runs/*.csv; do echo "### $(basename $f)"; python3 -I "$HERE/scripts/summarize_filters.py" "$f"; done > out/filter_summary.txt
grep -E "^k=(60|100|1000|-1000|0|20) " out/queries/fixture_fixedtol.txt > out/queries_fixedtol_subset.txt
./bin/filter_harness_ubsan_ndebug out/queries_fixedtol_subset.txt 1000000 > out/ubsan_ndebug.csv 2> out/ubsan_ndebug.stderr || true
./bin/filter_harness_ubsan_assert out/queries_fixedtol_subset.txt 1000000 > out/ubsan_assert.csv 2> out/ubsan_assert.stderr || echo "assert build aborted (expected): $?" >> out/ubsan_assert.stderr
grep -E "^k=(-300|-40|-20|0|10|20|40|60|100) " out/queries/fixture_scaledtol.txt > out/fixture_archive_scales.txt
./bin/rational_harness out/fixture_archive_scales.txt > out/rational_fixture.csv
./bin/rational_harness out/queries/rand_Tnone_L0.txt > out/rational_rand_Tnone_L0.csv
./bin/ms_check > out/ms_check.txt
./bin/filter_eval_accuracy > out/filter_eval_accuracy.txt
python3 -I "$HERE/scripts/error_bound_check.py" > out/error_bound_check.txt
python3 -I "$HERE/scripts/error_search.py" 7 20000 > out/error_search_seed7_N20000.txt
for o in $(find build/CMakeFiles/tight_inclusion.dir -name '*.o'); do
  echo "$(basename $o): $(objdump -d $o | grep -cE 'vfn?m(add|sub)' || true)"; done > out/fma_counts.txt
echo DONE
