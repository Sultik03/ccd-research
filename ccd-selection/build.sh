#!/usr/bin/env bash
set -eu
deps=${CCD_DEPS:-"$PWD/external"}
cmake_bin=${CMAKE_BIN:-cmake}
"$cmake_bin" -S . -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_EXPORT_COMPILE_COMMANDS=ON -DTI_SRC="$PWD/external/Tight-Inclusion" -DEIGEN_SRC="$deps/eigen-3.4.0" -DSPDLOG_SRC="$deps/spdlog"
"$cmake_bin" --build build -j2 --target ccd_bench
cp build/compile_commands.json provenance/compile_commands.json
cp build/ti/CMakeFiles/tight_inclusion.dir/flags.make provenance/library-flags.txt
