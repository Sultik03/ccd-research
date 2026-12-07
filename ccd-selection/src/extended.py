"""Longer separate-process measurements of every query censored in either traversal.
Each output carries its own budget. A timeout has no solver result."""
from pathlib import Path
import os,csv,subprocess,signal,time,resource
from timing import preflight
import pandas as pd
def limitmem():resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
def run(i,m,seconds,rep,w):
    ids=Path('notes/extend.ids');ids.write_text(str(i)+'\n')
    t=time.perf_counter()
    res=subprocess.run(['taskset','-c',str(min(os.sched_getaffinity(0))),'build/ccd_bench','screen',ids,str(m),'0',str(seconds*1000)],preexec_fn=limitmem,capture_output=True,text=True)
    wall=time.perf_counter()-t
    if res.returncode==0:
        idx,hit,toi,tol,ns=res.stdout.strip().split(',');status='ok'
    else:
        status='timeout' if res.returncode==-signal.SIGALRM else ('memory_limit' if 'bad_alloc' in res.stderr else 'process_exit')
        hit=toi=tol=ns=''
    w.writerow([i,m,rep,seconds,wall,status,hit,toi,tol,ns,res.returncode])
if __name__=='__main__':
    a,b=[preflight(m) for m in (0,1)]
    ids=list(a.index[(a.status!='ok')|(b.status!='ok')])
    # Fixed order interleaves tails with a separate RNG. Repeat any fast alternative as well.
    import random
    tasks=[(i,m) for i in ids for m in (0,1)]
    random.Random(4097).shuffle(tasks)
    with open('results/extended.csv','w',buffering=1) as fp:
        w=csv.writer(fp);w.writerow('id method rep limit_s elapsed_wall_s status hit toi output_tolerance solver_ns return_code'.split())
        for i,m in tasks:run(i,m,30 if m==0 else 45,0,w)
