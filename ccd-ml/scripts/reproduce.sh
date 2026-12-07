#!/usr/bin/env bash
# Run in a fresh extracted research package.
set -euo pipefail
P=$(cd "$(dirname "$0")/.." && pwd);ROOT=$(cd "$P/.." && pwd)
cd "$P"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export WORKSPACE_DATA="$ROOT" PHASE1_BUILD="$ROOT/ccd-p2/build/baseref"
for repo in Tight-Inclusion spdlog;do
  if [[ ! -d "$ROOT/$repo/.git" ]];then python3 "$ROOT/handoff/restore.py" "$repo" "$ROOT/$repo";fi
done
if [[ ! -d "$ROOT/eigen-3.4.0" ]];then tar -xzf "$ROOT/archives/eigen.tar.gz" -C "$ROOT";fi
bash "$ROOT/ccd-p2/scripts/bootstrap.sh"
bash "$ROOT/ccd-p2/scripts/build.sh"
bash "$ROOT/ccd-p2/scripts/link.sh"
bash scripts/build.sh
bash scripts/deep_build.sh
bash scripts/meta_build.sh
if [[ "${1:-}" = "--build-only" ]]; then python3 scripts/smoke.py; exit 0; fi
python3 scripts/data.py
python3 scripts/headroom.py
python3 scripts/oracle.py
python3 scripts/collect.py
python3 scripts/fit.py
python3 scripts/evaluate.py valid
python3 scripts/evaluate.py test
python3 scripts/extra.py
python3 scripts/deep.py
python3 scripts/meta.py
python3 scripts/check_challenges.py
python3 scripts/summarize.py
python3 scripts/provenance.py
python3 scripts/report.py
python3 scripts/verify.py
