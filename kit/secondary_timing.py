"""Repeat real solvers on older samples; concatenate shuffled passes for timing stability."""
from pathlib import Path
import random,csv,subprocess,os
K=Path(__file__).resolve().parent;D=Path('derived');R=K/'results'
ids=list(map(int,(D/'older.ids').read_text().split()));rng=random.Random(20913)
modes=[('original','base'),('policy','base'),('policy','look'),('policy','time2'),('policy','space2'),('policy','shadow')]
with (R/'secondary_batches.csv').open('w') as f:
    w=csv.writer(f);w.writerow(['round','build','mode','queries','ns','hits','sum_toi'])
    for rep in range(8):
        block=[]
        for _ in range(16):rng.shuffle(ids);block.extend(ids)
        p=D/'older.batch';p.write_text(''.join(f'{i}\n' for i in block))
        rng.shuffle(modes)
        for build,mode in modes:
            a=subprocess.check_output(['taskset','-c',str(min(os.sched_getaffinity(0))),f'build-{build}/bench',D/'legacy.bin',p,mode,'batch'],text=True).strip().split(',')
            w.writerow([rep,build,mode,len(block),*a])
