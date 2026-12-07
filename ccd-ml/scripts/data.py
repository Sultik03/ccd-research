from pathlib import Path
import hashlib,math,random
import numpy as np,pandas as pd
P=Path(__file__).resolve().parents[1]; prev=P.parent/'ccd-p2'; D=P/'data'
q=pd.read_csv(prev/'data/metadata.csv',keep_default_na=False)
q=q[q.group.isin(['main','stream'])].copy()
groups={}
for src,n in [('nyu',3),('older',2)]:
    names=sorted(q.loc[q.source==src,'scene'].unique());random.Random(316207).shuffle(names)
    groups.update({s:'train' if i<n else 'valid' if i==n else 'test' for i,s in enumerate(names)})
q['part']=q.scene.map(groups)
x=np.fromfile(prev/'data/input.bin','<f8').reshape(-1,28)
def geom(v):
    ratios=[float(f).as_integer_ratio() for f in v[:24]]
    den=max(d for n,d in ratios)
    points=np.array([n*(den//d) for n,d in ratios],dtype=object).reshape(2,4,3)
    delta=points[:,1:]-points[:,:1]
    divisor=math.gcd(den,*map(int,delta.flat))
    edges=sorted(tuple(int(i)//divisor for i in delta[:,k].flat) for k in range(3))
    return hashlib.sha256(repr((den//divisor,edges)).encode()).hexdigest()
q['geometry_group']=[geom(x[i]) for i in q.row]
q['scale']=[max(abs(x[i,:24])) for i in q.row]; q['frame_or_file']=q.id.str.split('/').str[-2];q['primitive']='VF'
q['truth_source']=np.where(q.source=='nyu','NYU Boolean / certified intervals for positives','older published Boolean')
stats=pd.concat([pd.read_csv(prev/f'results/{p}-6.csv') for p in ('confirm','policy')]).set_index('row')
q['tests']=q.row.map(stats.tests);q['splits']=q.row.map(stats.splits)
cert=pd.read_csv(prev/'results/separation.csv').set_index('row');q['certified_above_tol']=q.row.map(cert.certified_above_distance_tol).fillna(0).astype(int)
q['exclude']=q.geometry_group.map(q.groupby('geometry_group').part.nunique())>1
q.to_csv(D/'enrollment.csv.gz',index=False);q=q[~q.exclude].copy()
assert q.groupby('geometry_group').part.nunique().max()==1 and q.groupby('sha256').part.nunique().max()==1
q['hard']=False;q['cost_sample']=False;q['headroom_sample']=False
for s,g in q.groupby('scene'):
    order=g.sort_values(['tests','id'],ascending=[False,True]);q.loc[order.index[:math.ceil(len(g)/10)],'hard']=True
    g=g.assign(score=[hashlib.sha256(('enroll316207/'+str(k)).encode()).hexdigest() for k in g.id]).sort_values('score')
    q.loc[g[g.splits>0].drop_duplicates('geometry_group').head(160).index,'cost_sample']=True
    q.loc[g.head(192).index,'headroom_sample']=True
q.to_csv(D/'cohort.csv.gz',index=False)
for name,group in q.groupby('part'):
    print(name,group.groupby(['scene']).size().to_dict(), 'cost sample',sum(group.cost_sample))
print('total',len(q))
