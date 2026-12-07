"""Timing uncertainty and costs of additional empirical admissibility constraints."""
import pandas as pd,numpy as np
from pathlib import Path
R=Path('results');q=pd.read_csv(R/'per_query.csv')
f=pd.read_csv(R/'full_batches.csv');b=pd.read_csv(R/'batches.csv');b['group']='common';b['passes']=1;b['method']=b.method.str.lower()
d=pd.concat([f,b]);d['normalized']=d.ns/d.passes
rng=np.random.default_rng(20261205);rows=[]
for tag,g in d.groupby('group'):
    p=g.pivot(index='round',columns='method',values='normalized')
    for name in p:
        if name=='dfs':continue
        paired=100*(1-p[name]/p.dfs)
        bs=np.median(rng.choice(paired,(5000,len(paired)),replace=True),axis=1)
        rows.append([tag,name,len(paired),np.median(p[name])/1e9,paired.median(),paired.min(),paired.max(),*np.quantile(bs,[.025,.975])])
pd.DataFrame(rows,columns='population method repeats median_s paired_median_saving_pct min_saving_pct max_saving_pct bootstrap_low_pct bootstrap_high_pct'.split()).to_csv(R/'timing_uncertainty.csv',index=False)
out=[]
for scene,g in q.groupby('scene'):
    keep=q[q.scene!=scene]; dfs=keep.dfs_ns.sum();bfs=keep.bfs_floor_ns.sum()
    out.append((scene,len(keep),dfs/1e9,bfs/1e9,keep.oracle_ns.sum()/1e9,100*(1-keep.oracle_ns.sum()/min(dfs,bfs))))
pd.DataFrame(out,columns='omitted_scene n dfs_s bfs_floor_s oracle_s saving_pct'.split()).to_csv(R/'leave_one_scene_out.csv',index=False)
# Neither filter uses benchmark labels for the deployed algorithms; oracle diagnostics may use them.
times=q[['bfs_ns','dfs_ns']]; strict=q.empirical_exact_oracle_ns
maybe_bfs=(q.bfs_hit==q.dfs_hit)&q.bfs_ns.notna()
no_extra=np.minimum(q.dfs_ns,q.bfs_ns.where(maybe_bfs,np.inf))
pd.DataFrame([('raw fastest finite observed',len(q),q.oracle_ns.sum()/1e9),('same Boolean as fixed DFS',len(q),no_extra.sum()/1e9),('published Boolean, conservative if time verified',strict.notna().sum(),strict.sum()/1e9)],columns=['restriction','covered','estimated_seconds']).to_csv(R/'admissibility.csv',index=False)
