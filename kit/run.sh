#!/usr/bin/env bash
# Run from an empty scratch workspace. Download ~2.32 GB of NYU archives.
set -euo pipefail
kit=$(cd "$(dirname "$0")" && pwd)
cpu=$(python3 -c 'import os;print(min(os.sched_getaffinity(0)))')
bash "$kit/fetch_sources.sh"
bash "$kit/build.sh"
g++ -std=c++17 -O3 -shared -fPIC "$kit/src/validate.cpp" -o validate.so
python3 "$kit/audit.py"
tar --warning=no-unknown-keyword -xzOf archives/armadillo-rollers.tar.gz armadillo-rollers/queries/3ee.csv >derived/pilot_3ee.csv
tar --warning=no-unknown-keyword -xzOf archives/armadillo-rollers.tar.gz armadillo-rollers/mma_bool/3ee_mma_bool.json >derived/pilot_3ee.json
python3 "$kit/roots.py"
python3 "$kit/exact.py"
python3 "$kit/degenerate.py"
python3 "$kit/measure.py" detail
python3 "$kit/measure.py" timing
python3 "$kit/secondary.py"
python3 "$kit/secondary_timing.py"
python3 "$kit/portfolio.py"
bash "$kit/supplement.sh"
taskset -c "$cpu" ./micro derived/coords.bin >"$kit/results/micro.csv"
python3 "$kit/sample_check.py"
./scales derived/coords.bin derived/scale.ids >"$kit/results/scales.csv"
python3 "$kit/corner_case.py"
python3 "$kit/paper_filter.py"
python3 "$kit/build_replay.py"
for group in main heldhard; do
    taskset -c "$cpu" build-replay/bench derived/coords.bin "derived/$group.ids" "$kit/results/replay_$group.csv"
done
python3 "$kit/noisy_replay.py"
flags=(-std=c++17 -O3 -DNDEBUG -mavx2 -I"$kit/src" -ITight-Inclusion/src -Ieigen-3.4.0)
g++ "${flags[@]}" "$kit/src/census.cpp" build-count/ti/libtight_inclusion.a build-count/spdlog/libspdlog.a -lgmpxx -lgmp -pthread -o census
python3 "$kit/census.py"
g++ "${flags[@]}" -march=native -mno-avx512f -mno-avx512pf -mno-avx512er -mno-avx512cd -Ispdlog/include "$kit/src/root_scores.cpp" build-original/ti/libtight_inclusion.a build-original/spdlog/libspdlog.a -pthread -o root-scores
./root-scores derived/coords.bin >"$kit/results/root_scores.csv"
g++ "${flags[@]}" "$kit/src/contact_reproducer.cpp" build-original/ti/libtight_inclusion.a build-original/spdlog/libspdlog.a -pthread -o contact-reproducer
./contact-reproducer >"$kit/results/contact_standalone.csv"
python3 "$kit/analyze.py"
python3 "$kit/figures.py"
python3 "$kit/report.py"
