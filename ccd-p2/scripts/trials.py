from pathlib import Path
import csv,os,random,subprocess,sys
import numpy as np,pandas as pd
from fractions import Fraction as F
p=Path(__file__).resolve().parents[1];os.chdir(p)
r=Path('results');d=Path('data')
pin=['taskset','-c',str(min(os.sched_getaffinity(0)))]
def run(binary,ids,filter,mode,kind):
    return subprocess.check_output(pin+['build/run-'+binary,d/'input.bin',ids,filter,str(mode),kind],text=True)
def table(binary,group,filt,mode,file):
    (r/file).write_text(run(binary,d/(group+'.ids'),filt,mode,'detail'))
if sys.argv[1]=='audit':
    for f in ['paper','scene','lin64','lin50','auto']:
        table('pristine','contrast',f,0,'audit-'+f+'.csv')
    table('defaultflags','contrast','paper',0,'audit-defaultflags.csv')
    meta=pd.read_csv(d/'metadata.csv',keep_default_na=False)
    base=pd.read_csv(r/'audit-paper.csv',float_precision='round_trip')
    matched=base.merge(meta,on='row',validate='one_to_one')
    real=matched[matched.source.isin(['older','nyu','stress'])]
    assert len(real)==19479 and real.admitted.all() and not ((real.label==1)&(real.hit==0)).any()
    for z in matched[(matched.admitted==1)&(matched.lo!='')].itertuples():
        assert z.hit==1 and F.from_float(z.toi)<=F(z.lo),z
elif sys.argv[1]=='policies':
    table('pristine','all-pilot','paper',0,'policy-0.csv')
    for mode in range(1,7):
        table('observe','all-pilot','paper',mode,f'policy-{mode}.csv')
    keys=['row','admitted','hit','toi','tol']
    a=pd.read_csv(r/'policy-0.csv',float_precision='round_trip')
    b=pd.read_csv(r/'policy-6.csv',float_precision='round_trip')
    assert a[keys].equals(b[keys])
elif sys.argv[1]=='time':
    rng=random.Random(1460612)
    tmp=Path('build');refs={mode:pd.read_csv(r/f'policy-{mode}.csv').set_index('row') for mode in range(7)}
    with (r/'timings.csv').open('w') as out:
        w=csv.writer(out);w.writerow(['round','group','mode','queries','ns','hits','sum_toi'])
        for rep in range(8):
            jobs=[]
            for g in ['nyu','older']:
                ids=list(map(int,(d/(g+'.ids')).read_text().split()));rng.shuffle(ids)
                fn=tmp/(g+'-shuffled.ids');fn.write_text(''.join(f'{i}\n' for i in ids))
                for mode in range(7):jobs.append((g,mode,fn,ids))
            rng.shuffle(jobs)
            for g,mode,fn,ids in jobs:
                value=run('normal' if mode else 'pristine',fn,'paper',mode,'batch').strip().split(',')
                assert int(value[1])==refs[mode].loc[ids].hit.sum()
                w.writerow([rep,g,mode,len(ids),*value]);out.flush()
else:raise ValueError(sys.argv[1])
