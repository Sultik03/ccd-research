from common import *
import json,gzip
config=json.loads((M/'selection.json').read_text());test=q[q.part=='test'];rng=np.random.default_rng(247309)
winners=list(dict.fromkeys([config['linear'],config['tree'],'imitation','tree-aggregate']))
panel=ids('micro',test[test.cost_sample])
rows=[]
for name in winners:
    raw=native(panel,13,'micro',M/(name+'.model'),'observe',loops=150)
    for s in raw.splitlines():
        rep,job,ns,n,checksum=s.split(',');rows.append([name,int(rep),int(job),int(ns),int(n),float(checksum)])
pd.DataFrame(rows,columns='model round task ns n checksum'.split()).to_csv(R/'micro.csv',index=False)
rawrows=[]
for rep in range(8):
    for scene,g in test[test.headroom_sample].groupby('scene'):
        panel=ids('distributions',g.iloc[rng.permutation(len(g))],True)
        methods=['B0','B3','B5','B6',config['linear'],config['tree']]
        rng.shuffle(methods)
        for name in methods:
            mode={'B0':0,'B3':3,'B5':5,'B6':6}.get(name,8)
            raw=native(panel,mode,'per',M/(name+'.model') if mode==8 else None)
            rawrows.extend(f'{rep},{scene},{name},'+line+'\n' for line in raw.splitlines())
with gzip.open(R/'test-per-query-times.csv.gz','wt') as f:
    f.write('round,scene,method,row,ns,repeats,hit,toi,tol,checksum\n');f.writelines(rawrows)
# Apply trained policies to the previously audited contact, stress and extreme-scale challenge set.
meta=pd.read_csv(prev/'data/metadata.csv',keep_default_na=False).set_index('row',drop=False)
g=meta[meta.group.isin(['contact','stress','fixture'])].copy();g['tests']=1
parts=[]
for name in ['B0',config['linear'],config['tree']]:
    mode=0 if name=='B0' else 8
    a=details(g,'challenges',mode,M/(name+'.model') if mode else None);a['method']=name;parts.append(a)
pd.concat(parts,ignore_index=True).to_csv(R/'challenge-detail.csv',index=False)
