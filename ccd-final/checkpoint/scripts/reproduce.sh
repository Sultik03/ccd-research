#!/usr/bin/env bash
# Full scientific replay in a new workspace, never writing into archived measurement directories.
set -euo pipefail
package=$(cd "$(dirname "$0")/.." && pwd)
workdir=$(realpath -m "${1:?Pass a new scratch directory}")
mkdir -p "$workdir"
if [[ -e "$workdir/kit" ]]; then echo "Use a fresh scratch directory" >&2; exit 1; fi
cd "$workdir"
cp -a "$package/legacy" kit
export CPM_SOURCE_CACHE="$workdir/cpm"
(cd "$package/methodology" && sha256sum -c SHA256SUMS.txt)
bash "$package/methodology/build_and_run.sh" "$workdir/official"
mkdir -p observed
cp official/out/{cex,fixture_scale,errsim_seed1_N20000,midpoint_check,vf_error_poly}.txt observed
cp official/out/fma_check.txt observed/fma-script-output.txt
python3 "$package/scripts/check_numerics.py" official/build observed
bash kit/fetch_sources.sh
bash kit/build.sh
python3 kit/build_replay.py
g++ -std=c++17 -O3 -shared -fPIC kit/src/validate.cpp -o validate.so
python3 kit/audit.py
python3 kit/roots.py
g++ -std=c++17 -O3 -DNDEBUG -mavx2 -Ikit/src -ITight-Inclusion/src -Ieigen-3.4.0 kit/src/census.cpp build-count/ti/libtight_inclusion.a build-count/spdlog/libspdlog.a -lgmpxx -lgmp -pthread -o census
python3 kit/census.py
python3 "$package/scripts/legacy_trials.py" kit detail
python3 "$package/scripts/legacy_trials.py" kit time
python3 "$package/scripts/summarize.py" kit/results processed
python3 "$package/scripts/check_times.py" kit/results derived/exact.json processed
python3 "$package/scripts/figures.py" --numerical observed --processed processed --output figures
