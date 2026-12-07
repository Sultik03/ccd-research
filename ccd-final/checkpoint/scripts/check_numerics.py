"""Verify contact using exact rationals of the binary64 inputs. Count disassembled instructions per symbol."""
from collections import Counter
from fractions import Fraction
from pathlib import Path
import csv
import hashlib
import math
import re
import subprocess
import sys

build, out = map(Path, sys.argv[1:])
expected = Path(__file__).resolve().parents[1] / 'methodology' / 'outputs'
with (out / 'exact-contact.csv').open('w') as f:
    writer = csv.writer(f)
    writer.writerow(['k', 's_exact', 'd_exact', 'contact_t', 'equals_B', 'unique_plane_crossing'])
    for k in [-300,-40,-20,0,10,20,40,60,100]:
        s,d = [Fraction.from_float(math.ldexp(1.0,k-p)) for p in (10,65)]
        z0,z1 = -s,s
        t = -z0 / (z1-z0)
        p = (-d,0,(1-t)*z0+t*z1)
        assert p == (-d,0,0) and t == Fraction(1,2) and z1>z0
        writer.writerow([k,s,d,t,True,True])
counts = {}
detail = []
for obj in ['avx.cpp.o','interval_root_finder.cpp.o','ccd.cpp.o']:
    path, = build.rglob(obj)
    listing = subprocess.check_output(['objdump','-d','-C',str(path)],text=True)
    per_symbol = Counter()
    for line in listing.splitlines():
        symbol = re.match(r'^[0-9a-f]+ <(.+)>:$',line)
        if symbol:
            name = line
        elif re.match(r'^\s*[0-9a-f]+:',line) and re.search(r'\bvfn?m(?:add|sub)\w*\b',line):
            per_symbol[name] += 1
    counts[obj] = sum(per_symbol.values())
    detail.extend(f'  {v} {s}' for s,v in sorted(per_symbol.items()))
(out/'fma_check_clean_build.txt').write_text(f'FMA instructions in avx.cpp.o: {counts["avx.cpp.o"]}\n')
(out/'fma_check.txt').write_text(''.join(f'{k} FMA count: {v}\n' for k,v in counts.items())+'\n'.join(detail)+'\n')
with (out/'comparison.csv').open('w') as f:
    w = csv.writer(f)
    w.writerow(['fixture','identical_bytes','supplied_sha256','fresh_sha256'])
    for file in sorted(expected.glob('*.txt')):
        a,b = [hashlib.sha256(p.read_bytes()).hexdigest() for p in (file,out/file.name)]
        w.writerow([file.name,a==b,a,b])
