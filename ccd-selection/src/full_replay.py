"""Native replay including the difficult tail. The post-hoc angular rule has no fitted parameters."""
import numpy as np,pandas as pd,os,subprocess,csv,sys
from pathlib import Path
from timing import preflight,q,write_order,cpu
R=Path('results');rng=np.random.default_rng(81351)
def main():
    act=pd.read_csv(R/'actions.csv').set_index('id').timing_oracle
    # For a previously censored branch, use a completed measurement or the actual time limit to rank.
    bounds=pd.concat([preflight(m).ns.rename(m) for m in (0,1)],axis=1)
    ext=pd.read_csv(R/'extended.csv')
    tails=(preflight(0).status!='ok')|(preflight(1).status!='ok')
    assert len(ext)==2*int(tails.sum())
    for r in ext.itertuples():
        if r.status=='ok':bounds.loc[r.id,r.method]=r.solver_ns
        elif r.status=='timeout':bounds.loc[r.id,r.method]=r.limit_s*1e9
    action=(bounds[1]<bounds[0]).astype('uint8')
    action.loc[act.index]=act.astype('uint8')
    path=Path('notes/full_oracle.bin');path.write_bytes(action.to_numpy().tobytes())
    pd.DataFrame({'id':action.index,'method':action.values}).to_csv(R/'full_actions.csv',index=False)
    groups={'all':q.id,'heldout':q.id[q.scene.isin(['mat-twist','cow-heads','rod-twist','puffer-ball'])],
            'older_simulation':q.id[q.collection=='simulation']}
    with open(R/'full_batches.csv','w',buffering=1) as out:
        out.write('group,round,method,n,passes,ns,hits,toi_sum\n')
        for group,ids in groups.items():
            for rep in range(3 if group=='all' else 9):
                order=write_order('full_batch',rng.permutation(ids))
                names=['dfs','oracle','angular']+([] if group=='all' else ['bfs'])
                rng.shuffle(names);passes=12 if group=='older_simulation' else 1
                for name in names:
                    text=subprocess.check_output(['taskset','-c',cpu,'build/ccd_selector',order,path,name,str(passes),str(rep)],text=True,timeout=300)
                    out.write(group+','+text);out.flush()
                print(group,rep,flush=True)
if __name__=='__main__':main()
