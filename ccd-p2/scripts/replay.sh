#!/usr/bin/env bash
set -euo pipefail
P=$(cd "$(dirname "$0")/.." && pwd);cd "$P"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export WORKSPACE_DATA=${WORKSPACE_DATA:-$P/deps} PHASE1_BUILD=${PHASE1_BUILD:-$P/build/baseref}
mkdir -p build provenance results
python3 - <<'EXTRACT'
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
p=Path("reference/claude_review_findings.zip")
assert sha256(p.read_bytes()).hexdigest()=="0258fd1aa871791f5ba9438e5fd26a141e7b17d219bc9d55f3cfc813f821003d"
with ZipFile(p) as z:
    assert z.testzip() is None
    z.extractall("incoming")
EXTRACT
bash scripts/bootstrap.sh
bash scripts/targeted.sh
bash scripts/build.sh
bash scripts/link.sh
g++ -std=c++17 -O2 -mavx2 -Isrc -I"$WORKSPACE_DATA/Tight-Inclusion/src" -I"$WORKSPACE_DATA/eigen-3.4.0" src/test_policy.cpp build/{avx,interval}.o -o build/test-policy
build/test-policy >results/test-policy.txt
python3 scripts/bound_crosscheck.py >results/independent-recurrence.txt
python3 scripts/review_evidence.py
python3 scripts/separation.py
python3 scripts/trials.py audit
python3 scripts/trials.py policies
python3 scripts/trials.py time
python3 scripts/confirm.py
python3 scripts/aggregate.py time
python3 scripts/final_tables.py
python3 scripts/control.py
