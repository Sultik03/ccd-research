import csv,hashlib,io,zipfile,json
from pathlib import Path
from fractions import Fraction as F
P=Path(__file__).resolve().parents[1]
def rows(name):
    with (P/name).open() as f:return list(csv.DictReader(f))
meta=rows('data/metadata.csv')
with (P/'data/input.bin').open('rb') as f:
    for row in meta:
        sample=f.read(224)
        assert hashlib.sha256(sample[:192]).hexdigest()==row['sha256']
    assert not f.read(1)
for output,control in [('policy-6','policy-0'),('confirm-6','confirm-0')]:
    for a,b in zip(rows('results/'+output+'.csv'),rows('results/'+control+'.csv'),strict=True):
        assert all(a[k]==b[k] for k in ['row','admitted','hit','toi','tol'])
z=rows('results/audit-paper.csv')
roots=[(q,s) for q,s in zip(meta,z,strict=True) if q['source']=='nyu' and q['lo']]
assert len(roots)==10181 and all(s['hit']=='1' and F.from_float(float(s['toi']))<=F(q['lo']) for q,s in roots)
assert sum(int(r['n']) for r in rows('results/nyu-domain.csv'))==1052610
assert len(rows('results/timings.csv'))==112 and len(rows('results/confirm-times.csv'))==240 and len(rows('results/plumbing-times.csv'))==32
assert json.loads((P/'results/claude-crosscheck.json').read_text())['corner_fma_counts']=={'phase1_default':0,'strict':0}
print('Passed frozen geometry, solver output parity, 10,181 exact interval comparisons, census population and timing coverage.')
