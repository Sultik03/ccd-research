"""Re-use audited Phase 1 data. Freeze enrollment before timing or comparing policies."""
from pathlib import Path
import csv, gzip, hashlib, json, math, random, struct
from fractions import Fraction as F
import numpy as np
import pandas as pd
P=Path(__file__).resolve().parents[1]; W=P.parent
D=P/'data';D.mkdir(exist_ok=True)
R=W/'ccd-final/checkpoint/raw/legacy'; old=W/'kit/results'
records=[]; binary=[]
def add(qid,source,scene,group,label,v,tol,scene_m,lo='',hi=''):
    v=np.asarray(v,dtype='<f8').reshape(8,3)
    records.append(dict(row=len(records),id=qid,source=source,scene=scene,group=group,label=int(label),lo=lo,hi=hi,sha256=hashlib.sha256(v.tobytes()).hexdigest()))
    binary.append(list(v.ravel())+[tol,*scene_m])
scenes={r['scene']:list(map(float,[r['max_x'],r['max_y'],r['max_z']])) for r in csv.DictReader((P/'results/nyu-domain.csv').open())}
queries=list(csv.DictReader((R/'queries.csv').open()))
coords=np.fromfile(R/'coords.bin','<f8').reshape(-1,8,3)
times={r['id']:(r['lower'],r['upper']) for r in csv.DictReader((R/'times_reference.csv').open()) if r['status']=='ok'}
for r in csv.DictReader((W/'ccd-final/checkpoint/processed/reference-fallback.csv').open()): times[r['id']]=('0','0')
for r,v in zip(queries,coords,strict=True):
    assert hashlib.sha256(v.tobytes()).hexdigest()==r['geometry_sha256']
    add(r['id'],'nyu' if r['group']!='stress' else 'stress',r['scene'],r['group'],r['label'],v,1e-6,scenes.get(r['scene'],np.abs(v).max(axis=0)),*times.get(r['id'],('','')))
oldq=list(csv.DictReader((old/'other_queries.csv').open()));oldv=np.fromfile(W/'derived/legacy.bin','<f8').reshape(-1,8,3)
for r,v in zip(oldq,oldv,strict=True):
    add('/'.join(r[k] for k in ['scene','file','index']),'older',r['scene'],'stream',r['label'],v,1e-6,np.abs(v).max(axis=0))
Q=P/'incoming/claude_review/results/queries'
for fixed in [False,True]:
    name='fixture_fixedtol_subset.txt' if fixed else 'fixture_archive_scales.txt'
    for line in (Q/name).read_text().splitlines():
        rid,*a=line.split(); vals=list(map(float.fromhex,a));v=np.asarray(vals[:24]).reshape(8,3)
        add(name+'/'+rid,'fixture',name,'fixture',1,v,vals[-2],np.abs(v).max(axis=0),'1/2','1/2')
# Matched translations of one deforming triangle. z crosses its plane only at t=1/2.
v=np.array([[.40625,.34375,-1],[0,0,0],[1,0,0],[0,1,0],[.40625,.34375,1],[0,0,0],[2,.25,0],[.25,1.5,0]])
assert np.array_equal((v[0]+v[4])/2, ((v[2]+v[6])+(v[3]+v[7]))/8)
for T in [0,2**10,2**20,2**30]:
    vt=v+T
    assert all(F(float(y))-T==F(float(x)) for x,y in zip(v.flat,vt.flat))
    add(f'deform_shift_{T}','paired','deforming','fixture',1,vt,1e-6,np.abs(vt).max(axis=0),'1/2','1/2')
# Known separated case over the triangle interior, exact minimum distance 2^-10.
g=np.array([[.25,.25,2**-10],[0,0,0],[1,0,0],[0,1,0],[.5,.25,2**-10],[0,0,0],[1,0,0],[0,1,0]])
add('parallel_gap','paired','parallel','fixture',0,g,1e-6,np.abs(g).max(axis=0))
np.array(binary,dtype='<f8').tofile(D/'input.bin')
q=pd.DataFrame(records);q.to_csv(D/'metadata.csv',index=False)
rng=random.Random(20261206)
for cohort,source,n in [('nyu','nyu',96),('older','older',128)]:
    ids=[]
    for scene,z in q[(q.source==source)&q.group.isin(['main','stream'])].groupby('scene',sort=True):
        ids+=sorted(rng.sample(list(z.index),n))
    rng.shuffle(ids);(D/(cohort+'.ids')).write_text(''.join(f'{i}\n' for i in ids))
def write(name,ids): (D/(name+'.ids')).write_text(''.join(f'{i}\n' for i in ids))
write('contrast',range(len(q)));write('fixtures',list(q.index[q.source.isin(['paired','fixture'])]))
write('all-pilot',list(map(int,(D/'nyu.ids').read_text().split()))+list(map(int,(D/'older.ids').read_text().split()))+list(q.index[q.source.isin(['paired','fixture'])]))
