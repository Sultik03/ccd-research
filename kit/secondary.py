"""Secondary sensitivity: independently sample the full older Sample-Queries VF files."""
from pathlib import Path
import csv,random,struct
from fractions import Fraction
import subprocess,os
K=Path(__file__).resolve().parent;R=K/'results';D=Path('derived')
rng=random.Random(120316)
rows=[]
with (D/'legacy.bin').open('wb') as out:
    for s in ['chain','cow-heads','golf-ball','mat-twist']:
        scenes=[]
        for p in sorted(Path('Sample-Queries',s,'vertex-face').glob('*.csv')):
            lines=p.read_bytes().splitlines()
            scenes.extend((p.stem,i,lines[8*i:8*i+8]) for i in range(len(lines)//8))
        for j in sorted(rng.sample(range(len(scenes)),min(len(scenes),2048))):
            frame,i,block=scenes[j]
            v=[]; labels=set()
            for line in block:
                fields=list(map(int,line.split(b',')));labels.add(fields[-1])
                v.extend(float(Fraction(fields[d],fields[d+1])) for d in (0,2,4))
            assert len(labels)==1
            out.write(struct.pack('<24d',*v));rows.append([s,frame,i,labels.pop()])
with (R/'other_queries.csv').open('w') as f:
    w=csv.writer(f);w.writerow(['scene','file','index','label']);w.writerows(rows)
ids=D/'older.ids';ids.write_text(''.join(f'{i}\n' for i in range(len(rows))))
for build,mode in [('count','base'),('count','look'),('original','base'),('count','time2'),('count','space2')]:
    with (R/f'other_{build}_{mode}.csv').open('w') as out:
        subprocess.run(['taskset','-c',str(max(os.sched_getaffinity(0))),f'build-{build}/bench',D/'legacy.bin',ids,mode,'detail'],stdout=out,check=True)
