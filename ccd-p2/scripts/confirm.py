"""Check three competitive rules on the remaining primary queries, with per-scene timing totals."""
import csv,os,random,subprocess
from pathlib import Path
import pandas as pd
p=Path(__file__).resolve().parents[1];os.chdir(p)
q=pd.read_csv('data/metadata.csv');rng=random.Random(1670612)
excluded=set(int(i) for g in ['nyu','older'] for i in Path(f'data/{g}.ids').read_text().split())
q=q[~q.row.isin(excluded) & ((q.group=='main') | (q.group=='stream'))]
pin=['taskset','-c',str(min(os.sched_getaffinity(0)))]
def run(binary,ids,m,action):
    return subprocess.check_output(pin+['build/run-'+binary,'data/input.bin',str(ids),'paper',str(m),action],text=True)
def write(path,rows):path.write_text(''.join(f'{i}\n' for i in rows))
ids=Path('data/confirm.ids');write(ids,q.row)
ref={}
for m in [0,3,5,6]:
    blob=run('observe' if m else 'pristine',ids,m,'detail')
    name=f'results/confirm-{m}.csv';Path(name).write_text(blob)
    ref[m]=pd.read_csv(name,float_precision='round_trip').set_index('row')
assert ref[0][['hit','toi','tol']].equals(ref[6][['hit','toi','tol']])
with Path('results/confirm-times.csv').open('w') as out:
    w=csv.writer(out);w.writerow(['round','group','scene','mode','n','ns','hits','sum_toi'])
    for rep in range(8):
        jobs=[]
        for (g,s),z in q.groupby(['source','scene'],sort=True):
            ix=list(z.row);rng.shuffle(ix);fname=Path('build')/('confirm-'+s+'.ids');write(fname,ix)
            jobs.extend((g,s,ix,fname,m) for m in [0,3,5])
        rng.shuffle(jobs)
        for g,s,ix,fname,m in jobs:
            result=run('normal' if m else 'pristine',fname,m,'batch').strip().split(',')
            assert int(result[1])==ref[m].loc[ix].hit.sum()
            w.writerow([rep,g,s,m,len(ix),*result]);out.flush()
