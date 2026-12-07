"""Sensitivity of the two double-censored cases to a 12 s process watchdog."""
import csv,subprocess,sys,os,signal,time,resource
from pathlib import Path
import pandas as pd
from timing import preflight
def restrict():
    resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
if __name__=='__main__':
    a,b=(preflight(m) for m in (0,1));ids=a.index[(a.status=='timeout')&(b.status=='timeout')]
    with open('results/long_tail.csv','w',buffering=1) as f:
        w=csv.writer(f);w.writerow(['id','method','limit_s','elapsed_wall_s','status','hit','toi','solver_ns','return_code'])
        for i in ids:
            for m in (1,0):
                p=Path('notes/tail.ids');p.write_text(str(i)+'\n');t=time.perf_counter()
                result=subprocess.run(['taskset','-c',str(min(os.sched_getaffinity(0))),'build/ccd_bench','screen',p,str(m),'0','12000'],capture_output=True,text=True,preexec_fn=restrict)
                seconds=time.perf_counter()-t
                if result.returncode==0:
                    ix,hit,toi,tol,ns=result.stdout.strip().split(',');w.writerow([i,m,12,seconds,'ok',hit,toi,ns,0])
                else:
                    status='timeout' if result.returncode==-signal.SIGALRM else 'memory_limit' if 'bad_alloc' in result.stderr else 'process_exit'
                    w.writerow([i,m,12,seconds,status,'','','',result.returncode])
