"""Read-only evidence checks, using only Python 3.11+ standard library."""
import csv,gzip,hashlib,json,math
from collections import Counter,defaultdict
from fractions import Fraction
from pathlib import Path
P=Path(__file__).resolve().parents[1];R=P/'results'
def rows(p):
    with (gzip.open(p,'rt') if p.suffix=='.gz' else p.open()) as f:return list(csv.DictReader(f))
q={int(v['row']):v for v in rows(P/'data/cohort.csv.gz')}
parts=defaultdict(set);geoms=defaultdict(set)
for i,v in q.items():parts[v['part']].add(v['scene']);geoms[v['geometry_group']].add(v['part'])
assert sum(map(len,parts.values()))==len(set.union(*parts.values()))==10 and all(len(v)==1 for v in geoms.values())
assert Counter(v['part'] for v in q.values())=={'train':10240,'test':6144,'valid':2849}
with (P.parent/'ccd-p2/data/input.bin').open('rb') as f:
    for i,v in q.items():
        f.seek(224*i);assert hashlib.sha256(f.read(192)).hexdigest()==v['sha256']
test={i for i,v in q.items() if v['part']=='test'}
for prefix in ('','deep-','strategy-'):
    methods=defaultdict(dict)
    for v in rows(R/(prefix+'test-detail.csv.gz')):
        i=int(v['row']);m=v['method'];assert i not in methods[m];methods[m][i]=v
    for m,z in methods.items():
        assert set(z)==test
        for i,v in z.items():
            gt=q[i]; assert int(v['cap'])==int(v['overflow'])==0 and float(v['tol'])<=1e-6
            if int(gt['label']):assert int(v['hit'])==1
            if gt['lo']:assert Fraction(float(v['toi']))<=Fraction(gt['lo'])
            if int(gt['certified_above_tol']):assert int(v['hit'])==0
        if m=='B6':assert all(all(z[i][k]==methods['B0'][i][k] for k in ['hit','toi','tol']) for i in test)
    timings=rows(R/(prefix+'test-times.csv'))
    by=defaultdict(set)
    for row in timings:
        k=tuple(row[c] for c in ('method','scene','subset'));rep=int(row['round']);assert rep not in by[k];by[k].add(rep)
        scene_rows=[i for i in test if q[i]['scene']==row['scene'] and (row['subset']=='full' or q[i]['hard']=='True')]
        assert len(scene_rows)==int(row['n']) and int(row['ns'])>0
        m='B0' if row['method']=='B0-repeat' else row['method'];loops=int(row['loops'])
        assert sum(int(methods[m][i]['hit']) for i in scene_rows)*loops==int(row['hits'])
    assert all(v==set(range(8)) for v in by.values())
    assert all((m,s,u) in by for m in methods for s in parts['test'] for u in ('full','hard'))
for prefix in ('','deep-'):
    for part in parts:
        for v in rows(R/(prefix+'states-'+part+'.csv.gz')):
            i=int(v['row']);assert q[i]['part']==part and q[i]['cost_sample']=='True'
            assert int(v['cost'+v['base']])==int(q[i]['tests']) and v['look']==v['teacher']
assert all(q[int(v['row'])]['part']=='train' for v in rows(R/'states-aggregate-train.csv.gz'))
meta={int(v['row']):v for v in rows(P.parent/'ccd-p2/data/metadata.csv')}
for v in rows(R/'all-challenge-detail.csv'):
    i=int(v['row']);gt=meta[i];hit=int(v['hit'])
    if hit>=0 and gt['label']=='1':assert hit==1
    if hit>=0 and gt['lo']:assert Fraction(float(v['toi']))<=Fraction(gt['lo'])
assert sum(int(v['n']) for v in rows(R/'oracle-summary.csv') if v['scene']=='pooled' and v['subset']=='test' and v['family']=='portfolio' and v['quality']=='True')==576
print('Passed split and geometry checks, intervention labels, all 6,144 test outputs per policy, exact TOIs, certificates, challenge results and paired timing coverage.')
