#!/usr/bin/env bash
set -euo pipefail
mkdir -p external
checkout() {
    local name=$1 url=$2 rev=$3 dest="external/$1"
    if [[ ! -d "$dest/.git" ]]; then
        git init -q "$dest"
        git -C "$dest" remote add origin "$url"
        git -C "$dest" fetch --depth=1 origin "$rev"
        git -C "$dest" checkout --quiet --detach "$rev"
    fi
    [[ "$(git -C "$dest" rev-parse HEAD)" == "$rev" ]]
    git -C "$dest" diff --exit-code HEAD -- .
}
org=https://github.com/Continuous-Collision-Detection
checkout Tight-Inclusion "$org/Tight-Inclusion.git" 6f84001a790a9d3362b7c13d410037140d83fa2c
checkout spdlog https://github.com/gabime/spdlog.git ad0e89cbfb4d0c1ce4d097e134eb7be67baebb36
if [[ ! -f external/eigen.tar.gz ]]; then
    curl -fLsS --retry 3 https://gitlab.com/libeigen/eigen/-/archive/3.4.0/eigen-3.4.0.tar.gz -o external/eigen.part
    mv external/eigen.part external/eigen.tar.gz
fi
echo '8586084f71f9bde545ee7fa6d00288b264a2b7ac3607b974e54d13e7162c1c72  external/eigen.tar.gz' | sha256sum -c
tar xzf external/eigen.tar.gz -C external
if [[ ${1:-solver} == data ]]; then
    checkout Sample-Queries "$org/Sample-Queries.git" a744562c7a842e9eee033fcea290e75a4a8e7b4e
    checkout Sample-Scalable-CCD-Data "$org/Sample-Scalable-CCD-Data.git" d1de594b017d98b37be67f02f74e541e74804109
fi
