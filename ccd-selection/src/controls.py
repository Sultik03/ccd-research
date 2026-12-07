"""Dyadic constructed contacts with analytical times, outside the sample."""
from fractions import Fraction as F
from pathlib import Path
import csv,os,struct,subprocess
from math import ldexp
p=Path('notes/controls');(p/'inputs').mkdir(parents=True,exist_ok=True)
s=2.**-10;d=2.**-65
a=(s,0,0);b=(-d,0,0);c=(s,s,0)
cases=[('previous_vertex_contact','vf',.5,[(-d,0,-s),a,b,c,(-d,0,s),a,b,c])]
for typ in ('ee','vf'):
    for name,z0,z1,ref in [('interior',-1,1,.5),('initial',0,1,0),('endpoint',-1,0,1),('miss',-1,-.25,None)]:
        if typ=='vf':
            face=[(0,0,0),(1,0,0),(0,1,0)];pts=[(.25,.25,z0),*face,(.25,.25,z1),*face]
        else:pts=[(-1,0,0),(1,0,0),(0,-1,z0),(0,1,z0),(-1,0,0),(1,0,0),(0,-1,z1),(0,1,z1)]
        cases.append((name,typ,ref,pts))
with (p/'inputs/xyz.bin').open('wb') as fp:
    for _,_,_,xs in cases:fp.write(struct.pack('<24d',*[x for v in xs for x in v]))
(p/'inputs/vf.bin').write_bytes(bytes([t=='vf' for _,t,_,_ in cases]))
(p/'ids').write_text(''.join(f'{i}\n' for i in range(len(cases))))
with open('results/control_cases.csv','w') as fp:
    w=csv.writer(fp);w.writerow(['id','name','type','true_time','rational_points'])
    for i,(name,t,r,xs) in enumerate(cases):w.writerow([i,name,t,r,' '.join(str(F(x)) for v in xs for x in v)])
with open('results/controls.csv','w') as f:
    f.write('id,method,automatic,horizon,cap,hit,toi,output_tolerance\n');f.flush()
    subprocess.run([str(Path('build/ccd_bench').resolve()),'controls','ids','0'],cwd=p,stdout=f,check=True)
