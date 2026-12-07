"""Reduce fresh legacy CSV files and compare deterministic records against optional archived files."""
from pathlib import Path
import argparse
import csv
import gzip
import hashlib
import json
import numpy as np
import pandas as pd

parser=argparse.ArgumentParser()
parser.add_argument('results',type=Path)
parser.add_argument('out',type=Path)
parser.add_argument('--previous',type=Path)
args=parser.parse_args()
r,out=args.results,args.out
out.mkdir(exist_ok=True,parents=True)
def table(name, source=r):
    return pd.read_csv(source/(name+'.csv'),float_precision='round_trip')
def stats(x):
    return dict(zip(('min','median','max'),map(float,np.percentile(x,[0,50,100]))))
def digest(path):
    opener=gzip.open if path.suffix=='.gz' else open
    with opener(path,'rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,obj):
    (out/name).write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n')
q=table('queries')
assert q.id.is_unique
modes=['base','rt','ru','rv','time2','space2','look']
a={m:table('count_'+m) for m in modes}
b=a['base']
orig=table('original_base')
outputs=['hit','toi','tol']
assert all(np.array_equal(z.row,np.arange(len(q))) for z in [*a.values(),orig])
assert b[outputs].equals(orig[outputs])
root=pd.concat([a[m].nodes for m in modes[:4]],axis=1).min(axis=1)
for mode in modes[1:4]:
    assert b[outputs].equals(a[mode][outputs])
def aggregate_error(z,mask):
    return {'fp':int((z.hit[mask]>q.label[mask]).sum()), 'fn':int((z.hit[mask]<q.label[mask]).sum())}
groups={'main':q.group=='main','heldhard':(q.group=='main') & (b.nodes>=128) & q.scene.isin(['cloth-ball','puffer-ball','rod-twist'])}
batch=table('batches')
port=table('portfolio_times')
decisions=table('portfolio_actions')
summary={}
for group,mask in groups.items():
    n=int(mask.sum())
    nb=int(b.nodes[mask].sum())
    look=a['look']
    sm=dict(n=n,positives=int(q.label[mask].sum()),base_nodes=nb,base_splits=int(b.splits[mask].sum()),root_saved_pct=100*(1-root[mask].sum()/nb),root_query_wins=int((root[mask]<b.nodes[mask]).sum()),look_saved_pct=100*(1-look.nodes[mask].sum()/nb),look_nodes=int(look.nodes[mask].sum()),look_probes=int(look.probes[mask].sum()),look_splits=int(look.splits[mask].sum()),base_errors=aggregate_error(b,mask),look_errors=aggregate_error(look,mask),changed_TOI=int((look.toi[mask]!=b.toi[mask]).sum()),changed_hit=int((look.hit[mask]!=b.hit[mask]).sum()),changed_tol=int((look.tol[mask]!=b.tol[mask]).sum()),root_equal_outputs=True)
    for key in ['min_tests_same_boolean','min_tests_same_outputs']:
        sm[key+'_saved_pct']=100*(1-decisions[key][mask].sum()/nb)
    def pivot(t,cols):
        matrix=t[t['round']>0].pivot(index='round',columns=cols,values='ns')
        assert len(matrix)==7 and not matrix.isna().any().any()
        return matrix
    bt=pivot(batch[batch.group==group],['build','mode'])
    pt=pivot(port[port.group==group],'oracle')
    rp=table('replay_'+group)
    assert (rp.queries==n).all()
    assert (rp[rp['mode']>0].decisions==sm['look_splits']).all()
    rt=pivot(rp,'mode')
    sm.update(look_time_ratio=stats(bt['policy','look']/bt['original','base']),look_same_binary_ratio=stats(bt['policy','look']/bt['policy','base']),dispatch_saved_pct=stats(100*(1-pt[1]/pt[0])),tape_saved_pct=stats(100*(1-rt[1]/rt[0])),dummy_saved_pct=stats(100*(1-rt[2]/rt[0])),budget_ns=stats((0.9*rt[0]-rt[1])/sm['look_splits']),dummy_increment_ns=stats((rt[2]-rt[1])/sm['look_splits']),original_seconds=stats(bt['original','base']/1e9))
    summary[group]=sm
summary['all']={'n':len(q),'by_group':{k:int(v) for k,v in q.group.value_counts().items()},'toi_different':int((b.toi!=a['look'].toi).sum()),'hit_different':int((b.hit!=a['look'].hit).sum()),'cap':int(b.cap.sum()),'overflow':int(b.overflow.sum())}
save('summary.json',summary)
c=pd.read_csv(r/'census.csv.gz',usecols=['scene','frame','index','label','hit','nodes','depth','cap','overflow'],dtype={'scene':'category'})
def census(z):
    hard=z.nodes>=128
    return {'queries':len(z),'positive':int(z.label.sum()),'negative':int((z.label==0).sum()),'FN':int((z.hit<z.label).sum()),'FP':int((z.hit>z.label).sum()),'at_least_128':int(hard.sum()),'hard_work_pct':100*z.nodes[hard].sum()/z.nodes.sum(),'tests':int(z.nodes.sum()),'median_tests':z.nodes.median(),'p99_tests':z.nodes.quantile(.99),'max_tests':int(z.nodes.max()),'median_depth':z.depth.median(),'max_depth':int(z.depth.max()),'caps':int(z.cap.sum()),'overflows':int(z.overflow.sum())}
pd.DataFrame([{'scene':s,**census(z)} for s,z in c.groupby('scene',observed=True)]+[{'scene':'All',**census(c)}]).to_csv(out/'census-by-scene.csv',index=False)
if args.previous:
    old=args.previous
    check=[]
    for name in ['archives.csv','queries.csv','frames.csv','root_archives.csv','legacy.csv','census.csv.gz']:
        ours,theirs=[digest(p/name) for p in [r,old]]
        check.append({'artifact':name,'comparison':'decompressed bytes' if name.endswith('.gz') else 'file bytes','identical':ours==theirs,'fresh_sha256':ours,'reference_sha256':theirs})
    for name in ['original_base']+['count_'+m for m in modes]:
        def scientific_hash(path):
            h=hashlib.sha256()
            with (path/(name+'.csv')).open() as f:
                for row in csv.DictReader(f):
                    del row['ns']
                    h.update((','.join(row.values())+'\n').encode())
            return h.hexdigest()
        ours,theirs=map(scientific_hash,[r,old])
        check.append({'artifact':name+'.csv','comparison':'all non-timing values in row order','identical':ours==theirs,'fresh_sha256':ours,'reference_sha256':theirs})
    pd.DataFrame(check).to_csv(out/'historical-comparison.csv',index=False)
