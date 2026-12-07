#!/usr/bin/env bash
# Compile in a scratch directory, using the released class from TeX Live or its pinned CTAN source.
set -euo pipefail
pub=$(cd "$(dirname "$0")/.." && pwd)
out=$(realpath -m "${1:?external directory required}")
case "$out/" in "$(dirname "$pub")/"*) echo 'Use external directory' >&2; exit 2;; esac
mkdir -p "$out"
class=$(kpsewhich IEEEtran.cls || true)
if [[ -z "$class" ]]; then
  curl -fLsS --retry 2 https://ctan.math.illinois.edu/macros/latex/contrib/IEEEtran/IEEEtran.cls -o "$out/IEEEtran.cls"
  echo "da751920a317ed318b7b5cd7fa585a6cc7d28502d457856382e9be24b10a3bd7  $out/IEEEtran.cls" | sha256sum -c -
fi
export SOURCE_DATE_EPOCH=1500000000 TEXINPUTS="$out:${TEXINPUTS:-}:"
cd "$pub/paper"
for pass in 1 2; do pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error -output-directory="$out" manuscript.tex; done
