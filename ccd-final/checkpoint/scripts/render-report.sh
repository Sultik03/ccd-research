#!/usr/bin/env bash
set -euo pipefail
package=$(cd "$(dirname "$0")/.." && pwd)
destination=$(realpath -m "${1:?Pass path for output PDF}")
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cd "$package/reports"
python3 - "$tmp" <<'PY'
from pathlib import Path
import re,sys
temp=Path(sys.argv[1])
s=Path('01_reproduction_report.md').read_text()
s=re.sub(r'^## ([2-6])\.',lambda m:r'\newpage'+'\n\n## '+m.group(1)+'.',s,flags=re.M)
# Preserve heading rows while assigning reading space to explanation cells.
s=s.replace('|---|---:|---|','|:--------------------------|---------:|:--------------------------------------------|')
s=s.replace('|---|---|','|:----------------------------|:------------------------------------------------------|')
s=s.replace('|---|---:|','|:---------------------------------------------------|---------------------:|')
s=s.replace('|---|---:|---:|','|:-------------------------------------------------|---------------:|---------------:|')
s=s.replace('](../figures/scale-contacts.png)','](../figures/scale-contacts.png){width=97%}').replace('](../figures/timing-ranges.png)','](../figures/timing-ranges.png){width=76%}')
(temp/'report.md').write_text(s)
PY
cat >"$tmp/header.tex" <<'TEX'
\usepackage{xcolor,fancyhdr}
\setlength{\headheight}{14pt}
\pagestyle{fancy}
\fancyhf{}
\lhead{\small\textsf{COMPUTATIONAL GEOMETRY}}
\rhead{\small\textsf{Phase 1 reproduction}}
\rfoot{\small\thepage}
\renewcommand{\headrulewidth}{0.25pt}
\setlength{\emergencystretch}{4em}
TEX
pandoc --from=markdown --pdf-engine=xelatex -V papersize=a4 \
  -V 'geometry:top=21mm,bottom=21mm,left=19mm,right=19mm' -V fontsize=10pt \
  -V mainfont='DejaVu Serif' -V sansfont='DejaVu Sans' -V monofont='DejaVu Sans Mono' \
  -V colorlinks=true -V urlcolor=teal -H "$tmp/header.tex" "$tmp/report.md" -o "$destination"
