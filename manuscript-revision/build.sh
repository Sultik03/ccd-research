#!/usr/bin/env bash
# Build the review PDF and retain the logs in a separate directory.
set -euo pipefail
src=$(cd -- "$(dirname -- "$0")" && pwd -P)
dest=${1:-"$src/build"}
mkdir -p "$dest"
dest=$(cd -- "$dest" && pwd -P)
if [[ "$dest" == "$src" ]]; then
  echo "Choose a separate build directory." >&2
  exit 2
fi
cp "$src/manuscript.tex" "$src/references.bib" "$dest/"
mkdir -p "$dest/assets" "$dest/styles"
cp "$src/assets/"* "$dest/assets/"
cd "$dest"
style() {
  local name=$1 digest=$2 url=$3 installed
  installed=$(kpsewhich "$name" || true)
  if [[ -n "$installed" ]] && [[ "$(sha256sum "$installed" | cut -d' ' -f1)" == "$digest" ]]; then
    cp "$installed" "styles/$name"
  elif ! ( cd styles && echo "$digest  $name" | sha256sum --check --status ) 2>/dev/null; then
    curl -fsSL --retry 2 "$url" -o "styles/$name.tmp"
    echo "$digest  styles/$name.tmp" | sha256sum --check --status
    mv "styles/$name.tmp" "styles/$name"
  fi
}
base=https://ctan.math.illinois.edu/macros/latex/contrib/IEEEtran
style IEEEtran.cls da751920a317ed318b7b5cd7fa585a6cc7d28502d457856382e9be24b10a3bd7 "$base/IEEEtran.cls"
style IEEEtran.bst 314f0ece704568faf827011bac498650691b2b5ee06320720830e782416d5a5f "$base/bibtex/IEEEtran.bst"
export TEXINPUTS="./styles:" BSTINPUTS="./styles:"
export SOURCE_DATE_EPOCH=1796688000 FORCE_SOURCE_DATE=1 TZ=UTC
for run in 1 2 3; do
  pdflatex -interaction=nonstopmode -halt-on-error -file-line-error manuscript.tex >"pass$run.log"
  if [[ $run == 1 ]]; then bibtex manuscript >bibtex.log; fi
done
if grep -Ei 'Warning|Overfull|Underfull|undefined|Rerun to get' pass3.log bibtex.log; then
  echo "Inspect the final logs." >&2
  exit 1
fi
pdfinfo manuscript.pdf | grep -E 'Pages:|Page size:'
echo "PDF and logs in $dest"
