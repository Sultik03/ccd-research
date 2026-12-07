"""Quick offline verification of the delivered measurements. Needs only Python's standard library."""
import csv
import gzip
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

root=Path(__file__).resolve().parents[1]
def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f))
def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
with ZipFile(root/'reference/ccd-methodology.zip') as z:
    assert z.testzip() is None
    for member in z.infolist():
        if member.is_dir():continue
        name=Path(member.filename).relative_to('ccd-methodology')
        assert (root/'methodology'/name).read_bytes()==z.read(member)
n=root/'raw/numerical'
for r in rows(n/'comparison.csv'):
    a=digest(root/'methodology/outputs'/r['fixture']);b=digest(n/r['fixture'])
    assert (a,b)==(r['supplied_sha256'],r['fresh_sha256'])
    assert (a==b)==(r['identical_bytes']=='True')
assert len(rows(n/'exact-contact.csv'))==9
s=json.loads((root/'processed/summary.json').read_text())
r=root/'raw/legacy'
census=rows(root/'processed/census-by-scene.csv')[-1]
with gzip.open(r/'census.csv.gz','rt') as f:
    count=pos=hard=fp=fn=0
    for item in csv.DictReader(f):
        y,hit,nodes=map(int,[item['label'],item['hit'],item['nodes']])
        count+=1; pos+=y; hard+=nodes>=128; fp+=hit>y; fn+=hit<y
assert (count,pos,hard,fp,fn)==tuple(int(census[k]) for k in ['queries','positive','at_least_128','FP','FN'])
q=rows(r/'queries.csv')
a,b=map(rows,[r/'count_base.csv',r/'count_look.csv'])
assert len(q)==len(a)==len(b)==s['all']['n']
assert sum(float(i['toi'])!=float(j['toi']) for i,j in zip(a,b))==s['all']['toi_different']
assert (r/'coords.bin').stat().st_size==len(q)*24*8
with (r/'coords.bin').open('rb') as f:
    for query in q:assert hashlib.sha256(f.read(24*8)).hexdigest()==query['geometry_sha256']
for g in ['main','heldhard']:
    replay=rows(r/('replay_'+g+'.csv'))
    assert len(replay)==24 and {int(i['round']) for i in replay}==set(range(8))
    assert {int(i['queries']) for i in replay}=={s[g]['n']}
print('Passed: supplied ZIP and raw numerical hashes, contact fixture count, census, geometry, TOI changes, and replay coverage.')
