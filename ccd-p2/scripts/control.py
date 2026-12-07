"""Paired same-action control on the complete confirmation samples."""
from pathlib import Path
import csv,os,subprocess,random
import pandas as pd
p=Path(__file__).resolve().parents[1];os.chdir(p);rng=random.Random(176206)
q=pd.read_csv('data/metadata.csv').set_index('row')
idx=[int(x) for x in Path('data/confirm.ids').read_text().split()]
q=q.loc[idx]
with Path('results/plumbing-times.csv').open('w') as o:
    w=csv.writer(o);w.writerow(['round','group','mode','n','ns','hits','sum_toi'])
    for rep in range(8):
        jobs=[]
        for g,z in q.groupby('source'):
            ids=list(z.index);rng.shuffle(ids);f=Path('build')/('control-'+g+'.ids')
            f.write_text(''.join(f'{i}\n' for i in ids))
            jobs.extend((g,len(z),f,m) for m in (0,6))
        rng.shuffle(jobs)
        for g,n,f,m in jobs:
            res=subprocess.check_output(['taskset','-c',str(min(os.sched_getaffinity(0))),'build/run-'+('normal' if m else 'pristine'),'data/input.bin',f,'paper',str(m),'batch'],text=True)
            w.writerow([rep,g,m,n,*res.strip().split(',')]);o.flush()
