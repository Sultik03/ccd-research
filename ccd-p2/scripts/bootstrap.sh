#!/usr/bin/env bash
# Create clean pinned dependency checkouts in WORKSPACE_DATA for a standalone replay.
set -euo pipefail
P=$(cd "$(dirname "$0")/.." && pwd)
W=${WORKSPACE_DATA:-$P/deps}
mkdir -p "$W"
fetch() {
    if ! test -d "$W/$1/.git"; then
        git init -q "$W/$1"
        git -C "$W/$1" remote add origin "$2"
        git -C "$W/$1" fetch -q --depth=1 origin "$3"
        git -C "$W/$1" checkout -q --detach FETCH_HEAD
    fi
    test "$(git -C "$W/$1" rev-parse HEAD)" = "$3"
    git -C "$W/$1" diff --quiet HEAD --
}
fetch Tight-Inclusion https://github.com/Continuous-Collision-Detection/Tight-Inclusion 6f84001a790a9d3362b7c13d410037140d83fa2c
fetch spdlog https://github.com/gabime/spdlog ad0e89cbfb4d0c1ce4d097e134eb7be67baebb36
if ! test -d "$W/eigen-3.4.0"; then
    curl -fLsS --retry 3 https://gitlab.com/libeigen/eigen/-/archive/3.4.0/eigen-3.4.0.tar.gz -o "$W/eigen.tar.gz"
    (cd "$W" && echo '8586084f71f9bde545ee7fa6d00288b264a2b7ac3607b974e54d13e7162c1c72  eigen.tar.gz' | sha256sum -c)
    tar xzf "$W/eigen.tar.gz" -C "$W"
fi
cmake -S "$P/scripts/native" -B "$P/build/baseref" -DCMAKE_BUILD_TYPE=Release \
    -DEIGEN_SRC="$W/eigen-3.4.0" -DSPDLOG_SRC="$W/spdlog" -DTI_SRC="$W/Tight-Inclusion"
cmake --build "$P/build/baseref" --target tight_inclusion -j2
