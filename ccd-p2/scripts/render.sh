#!/usr/bin/env bash
set -euo pipefail
P=$(cd "$(dirname "$0")/.." && pwd);cd "$P"
mkdir -p build/report
python3 - <<'PY'
from pathlib import Path
a=Path('reports/02_numerical_correctness_audit.md').read_text()
b=Path('reports/03_mathematical_baselines.md').read_text()
# Make the long audit table readable and keep the two pairs of sections together on the PDF pages.
rows=[]
for line in a.splitlines():
    if line.startswith('| Issue ') or line.startswith('|---'):continue
    if line.startswith('| '):
        topic,body=line.strip('| ').split(' | ',1);rows+=['**'+topic+'.** '+body,'']
    else:rows.append(line)
a='\n'.join(rows).replace('## Configuration and coverage',r'\newpage'+'\n\n## Configuration and coverage')
b=b.replace('## Confirmation and implications for ML',r'\newpage'+'\n\n## Confirmation and implications for ML')
b=b.replace('|---|---:|---:|---:|','|:------------------------------|-----------------:|------------------:|----------------:|').replace('|---|---:|---:|---:|---:|','|:--------------|--------------------:|-------------------:|--------------:|-------------:|')
Path('build/report/compiled.md').write_text(a+'\n\n'+r'\newpage'+'\n\n'+b)
PY
cat >build/report/header.tex <<'TEX'
\usepackage{fancyhdr}
\pagestyle{fancy}
\fancyhf{}
\lhead{\small\sffamily Adaptive continuous collision detection}
\rhead{\small\sffamily Numerical audit and baselines}
\rfoot{\small\thepage}
\setlength{\headheight}{14pt}
\setlength{\emergencystretch}{4em}
TEX
pandoc --pdf-engine=xelatex -V papersize=a4 -V fontsize=10pt -V 'geometry:top=21mm,bottom=21mm,left=19mm,right=19mm' -V mainfont='DejaVu Serif' -V sansfont='DejaVu Sans' -V monofont='DejaVu Sans Mono' -V colorlinks=true -V urlcolor=teal -H build/report/header.tex build/report/compiled.md -o checkpoint.pdf
