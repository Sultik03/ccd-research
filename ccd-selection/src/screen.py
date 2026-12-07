"""Run isolated preflights; SIGALRM records a censored result without changing the solver."""
import csv,os,signal,subprocess,sys
from pathlib import Path
import pandas as pd
q=pd.read_csv('inputs/queries.csv')
D=Path('notes');D.mkdir(exist_ok=True)
cpu=str(min(os.sched_getaffinity(0)))
def screen(ids,method,ms,dst):
    order=D/f'screen{method}.ids';order.write_text(''.join(f'{i}\n' for i in ids))
    k=0;rows=[]
    with open(dst,'w',buffering=1) as fp:
        w=csv.writer(fp);w.writerow(['id','hit','toi','output_tolerance','ns','status'])
        while k<len(ids):
            proc=subprocess.Popen(['taskset','-c',cpu,'build/ccd_bench','screen',order,str(method),str(k),str(ms)],stdout=subprocess.PIPE,text=True)
            for row in csv.reader(proc.stdout):
                assert int(row[0])==ids[k],(row,k);w.writerow(row+['ok']);k+=1
            ret=proc.wait()
            if ret==-signal.SIGALRM:
                w.writerow([ids[k],'','','',ms*1000000,'timeout']);rows.append(ids[k]);k+=1
            elif ret:raise RuntimeError(('unrecognized solver process exit',ret,k))
    return rows
if __name__=='__main__':
    for m in [0,1]:
        idx=list(q.id);failed=screen(idx,m,250,f'results/screen{m}.csv')
        print('method',m,'initial timeouts',len(failed),flush=True)
        if not failed:
            Path(f'results/retry{m}.csv').unlink(missing_ok=True)
        if failed:
            # Retry long cases, in an externally limited process. Keep every timeout.
            screen(failed,m,2000,f'results/retry{m}.csv')
