"""Warm single-threaded native repetitions and independent oracle replays."""
import csv,os,random,subprocess,sys
from pathlib import Path
import pandas as pd, numpy as np
R=Path('results');D=Path('notes')
q=pd.read_csv('inputs/queries.csv');cpu=str(min(os.sched_getaffinity(0)))
def preflight(m):
    d=pd.read_csv(R/f'screen{m}.csv',float_precision='round_trip').set_index('id')
    p=R/f'retry{m}.csv'
    if p.exists():
        extra=pd.read_csv(p,float_precision='round_trip').set_index('id')
        assert set(extra.index)==set(d.index[d.status=='timeout'])
        d.loc[extra.index]=extra
    assert len(d)==len(q)
    return d
def run(mode,order,arg,more=()):
    return subprocess.check_output(['taskset','-c',cpu,'build/ccd_bench',mode,str(order),str(arg),*map(str,more)],text=True,timeout=360)
def write_order(name,ids):
    path=D/(name+'.ids');path.write_text(''.join(f'{i}\n' for i in ids));return path
def main():
    a=preflight(0);b=preflight(1)
    ids=q.id[(a.status=='ok').to_numpy()&(b.status=='ok').to_numpy()].to_numpy()
    all_ids=write_order('all',q.id);order=write_order('common',ids)
    with open(R/'features.csv','w') as f:
        f.write('id,separation2,motion2,scale2,shape,swept_gap2,length_ratio2,peak,fixed_rule\n');f.write(run('features',all_ids,0))
    print('paired timing panel',len(ids),flush=True)
    rng=np.random.default_rng(79451)
    with open(R/'timings.csv','w',buffering=1) as f:
        f.write('round,id,bfs_ns,dfs_ns,bfs_hit,bfs_toi,dfs_hit,dfs_toi\n')
        for rep in range(10):
            order=write_order('shuffled',rng.permutation(ids))
            response=run('detail',order,rep)
            f.writelines(f'{rep},{line}\n' for line in response.splitlines())
            print('paired',rep,flush=True)
    t=pd.read_csv(R/'timings.csv');sc=t[t['round']<5].groupby('id')[['bfs_ns','dfs_ns']].median()
    actions=np.zeros(len(q),dtype='uint8');actions[sc.index]=(sc.dfs_ns<sc.bfs_ns)
    (D/'oracle.bin').write_bytes(actions.tobytes())
    dev=~q.scene.isin(['cow-heads','mat-twist','rod-twist','puffer-ball'])
    train=sc.join(q.set_index('id')[['type']]);lookup=train[train.index.isin(q.id[dev])].groupby('type')[['bfs_ns','dfs_ns']].sum()
    type_act=q.type.map((lookup.dfs_ns<lookup.bfs_ns).astype(int).to_dict()).to_numpy(dtype='uint8')
    (D/'type.bin').write_bytes(type_act.tobytes())
    pd.DataFrame({'id':sc.index,'timing_oracle':actions[sc.index],'type_rule':type_act[sc.index]}).to_csv(R/'actions.csv',index=False)
    # All whole-batch replays use the same inputs per round, at native speed. Pretrained oracle lookup excludes feature costs.
    modes={'BFS':(0,None),'DFS':(1,None),'ranking_oracle':(2,D/'oracle.bin'),'type_rule_lookup':(2,D/'type.bin'),'hand_rule_inclusive':(8,None)}
    with open(R/'batches.csv','w',buffering=1) as fp:
        w=csv.writer(fp);w.writerow(['round','method','n','ns','hits','toi_sum'])
        for rep in range(7):
            order=write_order('batch',rng.permutation(ids));names=list(modes);rng.shuffle(names)
            for name in names:
                arg,func=modes[name];res=run('batch',order,arg,[func] if func else []).strip().split(',')
                w.writerow([rep,name,len(ids),*res])
            print('batch',rep,flush=True)
    with open(R/'overheads.csv','w') as fp:
        w=csv.writer(fp);w.writerow(['round','component','n','ns','checksum'])
        for rep in range(21):
            order=write_order('micro',rng.permutation(q.id));names=['features','feature_and_decision','read_type','decision_cached','eq5_filter'];rng.shuffle(names)
            for name in names:
                code={'features':3,'feature_and_decision':4,'read_type':5,'decision_cached':6,'eq5_filter':7}[name]
                cost,_,checksum=run('batch',order,code,['unused',32]).strip().split(',')
                w.writerow([rep,name,len(q)*32,cost,checksum])
if __name__=='__main__':main()
