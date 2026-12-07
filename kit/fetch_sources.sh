#!/usr/bin/env bash
set -euo pipefail
kit=$(cd "$(dirname "$0")" && pwd)
fetch() {
    local dir=$1 url=$2 rev=$3
    if [[ ! -d $dir/.git ]]; then
        git init -q "$dir"
        git -C "$dir" remote add origin "$url"
        git -C "$dir" fetch --depth=1 origin "$rev"
        git -C "$dir" checkout -q --detach FETCH_HEAD
    fi
    [[ $(git -C "$dir" rev-parse HEAD) == "$rev" ]]
    git -C "$dir" diff --exit-code HEAD --
}
org=https://github.com/Continuous-Collision-Detection
fetch Tight-Inclusion "$org/Tight-Inclusion.git" 6f84001a790a9d3362b7c13d410037140d83fa2c
fetch Sample-Scalable-CCD-Data "$org/Sample-Scalable-CCD-Data.git" d1de594b017d98b37be67f02f74e541e74804109
fetch Sample-Queries "$org/Sample-Queries.git" a744562c7a842e9eee033fcea290e75a4a8e7b4e
fetch spdlog https://github.com/gabime/spdlog.git ad0e89cbfb4d0c1ce4d097e134eb7be67baebb36
mkdir -p archives
if [[ ! -f archives/eigen.tar.gz ]]; then
    curl -fLsS --retry 3 https://gitlab.com/libeigen/eigen/-/archive/3.4.0/eigen-3.4.0.tar.gz -o archives/eigen.tar.gz
fi
echo '8586084f71f9bde545ee7fa6d00288b264a2b7ac3607b974e54d13e7162c1c72  archives/eigen.tar.gz' | sha256sum -c
tar xzf archives/eigen.tar.gz
python3 "$kit/fetch_archives.py"
python3 - "$kit" <<'PY'
import csv,hashlib,pathlib,sys
for row in csv.DictReader(open(pathlib.Path(sys.argv[1])/'provenance/pinned_archives.csv')):
    p=pathlib.Path('archives')/(row['scene']+'.tar.gz')
    with p.open('rb') as f: assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256'],p
PY
