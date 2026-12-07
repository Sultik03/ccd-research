"""Rebuild ordered sampling identifiers using already-fitted teacher/DAgger models."""
import argparse
import csv
import hashlib
import itertools
import os
import subprocess
import tempfile
import numpy as np
import pandas as pd
from frozen import PUB,REPO,require,Path

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('binary',type=Path);p.add_argument('data',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
    require(not a.out.resolve().is_relative_to(REPO),'external output required')
    c=pd.read_csv(a.data/'cohort.csv.gz')
    jobs=[('teacher-train','train',11,None),('teacher-valid','valid',12,None)]
    jobs += [(f'dagger-{r}-d{d}','train',100*r+d,PUB/f'models/round{r-1}/F13-d{d}.tree') for r in [1,2] for d in [4,6,8]]
    totals={}
    with tempfile.TemporaryDirectory() as tmp, a.out.open('w') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['collection','seed','row','visited_multi','retained','ordered_step_i64le_sha256'])
        for name,part,seed,model in jobs:
            rng=np.random.default_rng(seed);rows=[]
            for scene,g in c[c.part==part].groupby('scene'):
                rr=g.loc[g.splits>0,'row'].to_numpy()
                rows.extend(sorted(rng.choice(rr,min(600,len(rr)),replace=False).tolist()))
            ids=Path(tmp)/'panel';ids.write_text(''.join(f'{n}\n' for n in rows))
            cmd=[a.binary,a.data/'input.bin',ids,'32' if model else '30','state-ids',model or '-','1']
            total=0
            with subprocess.Popen(cmd,stdout=subprocess.PIPE,text=True,env=dict(os.environ,CCD_LAYOUT='pointer',CCD_FEATURES='F13',FIN_WARM='0')) as proc:
                reader=csv.reader(proc.stdout);require(next(reader)==['row','step'],'wrong trace header')
                grouped=itertools.groupby(reader,lambda l:int(l[0]));current=next(grouped,None)
                for row in rows:
                    steps=[]
                    if current and current[0]==row:
                        steps=[int(l[1]) for l in current[1]];current=next(grouped,None)
                    n=len(steps);idx=np.sort(rng.choice(n,400,replace=False)) if n>400 else np.arange(n)
                    chosen=np.asarray(steps,dtype='<i8')[idx.astype(int)]
                    w.writerow([name,seed,row,n,len(chosen),hashlib.sha256(chosen.tobytes()).hexdigest()])
                    total+=len(chosen)
                require(current is None and proc.wait()==0,'trace incomplete or out of order')
            totals[name]=total
    require(totals['teacher-valid']==101816 and totals['teacher-train']==437603,'teacher sample mismatch')
    require(sum(totals[k] for k in totals if k!='teacher-valid')==3254371,'final aggregate mismatch')
    require(totals['teacher-train']+sum(v for k,v in totals.items() if k.startswith('dagger-1'))==1853696,'round-one mismatch')
    print(totals)
if __name__=='__main__':main()
