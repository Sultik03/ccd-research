#!/usr/bin/env bash
# Install just the pinned Python source tree for the WXF decoder in a reviewer-owned scratch path.
set -euo pipefail
dest=$(realpath -m "${1:?new external decoder directory required}")
test ! -e "$dest"
mkdir -p "$(dirname "$dest")"
tmp=$(mktemp -d "$(dirname "$dest")/.ccd-decoder.XXXXXXXX")
trap 'rm -rf "$tmp"' EXIT
url=https://files.pythonhosted.org/packages/5d/49/c8d3cfa2f9b11f9a0814f6e9933fee853a8ff8d641567e1c4512966ded23/wolframclient-1.4.0.tar.gz
curl -fLsS --retry 3 "$url" -o "$tmp/source.tgz"
echo "59f1f0a71257fa79c444cc9489097fe74e2c7890157f252a961cea406e17e9fb  $tmp/source.tgz" | sha256sum -c -
tar xzf "$tmp/source.tgz" -C "$tmp"
mv "$tmp/wolframclient-1.4.0" "$dest"
