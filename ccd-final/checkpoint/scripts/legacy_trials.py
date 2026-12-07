"""Rerun the supplied legacy policy experiments. Run inside the historical build workspace."""
import argparse
import csv
import os
from pathlib import Path
import random
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('kit', type=Path, help='isolated legacy/ copy containing results/queries.csv from audit.py')
parser.add_argument('stage', choices=['detail', 'time'])
args = parser.parse_args()
kit = args.kit.resolve()
raw = kit/'results'
data = Path('derived/coords.bin')
rows = list(csv.DictReader((raw/'queries.csv').open()))
pin = ['taskset','-c',str(min(os.sched_getaffinity(0)))]

def write_ids(name, values):
    path = Path('derived') / (name+'.ids')
    path.write_text(''.join(f'{i}\n' for i in values))
    return path

if args.stage=='detail':
    ids = write_ids('all',range(len(rows)))
    for build, name in [('original','base')]+[('count',m) for m in ['base','rt','ru','rv','time2','space2','look']]:
        with (raw/f'{build}_{name}.csv').open('w') as f:
            subprocess.run(pin+[f'build-{build}/bench',data,ids,name,'detail','1000000'],stdout=f,check=True)
    sys.exit(0)

base = list(csv.DictReader((raw/'count_base.csv').open()))
look = list(csv.DictReader((raw/'count_look.csv').open()))
main = [i for i,r in enumerate(rows) if r['group']=='main']
held = [i for i in main if rows[i]['scene'] in {'rod-twist','puffer-ball','cloth-ball'} and int(base[i]['nodes'])>=128]
rng = random.Random(88013)
# Reconstruct all seven original jobs before shuffling. Time only the three relevant jobs.
all_jobs = [('original','base'),('original','bfs')]+[('policy',m) for m in ('base','time2','space2','look','shadow')]
keep = {('original','base'),('policy','base'),('policy','look')}
with (raw/'batches.csv').open('w') as f:
    w=csv.writer(f)
    w.writerow(['round','group','build','mode','queries','ns','hits','sum_toi'])
    for repeat in range(8):
        jobs=[]
        for group, members in [('main',main),('heldhard',held)]:
            order=members.copy()
            rng.shuffle(order)
            path=write_ids(group,order)
            jobs.extend((group,members,path,b,m) for b,m in all_jobs)
        rng.shuffle(jobs)
        for group,members,path,b,m in jobs:
            if (b,m) not in keep:
                continue
            res=subprocess.check_output(pin+[f'build-{b}/bench',data,path,m,'batch','1000000'],text=True).strip().split(',')
            assert int(res[1])==sum(int((look if m=='look' else base)[i]['hit']) for i in members)
            w.writerow([repeat,group,b,m,len(members),*res])
            f.flush()
# This unchanged script generates fresh Boolean/tolerance-matching choices and times both dispatch arms.
subprocess.run([sys.executable,kit/'portfolio.py'],check=True)
for group in ['main','heldhard']:
    subprocess.run(pin+['build-replay/bench',data,f'derived/{group}.ids',raw/f'replay_{group}.csv'],check=True)
