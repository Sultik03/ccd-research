from pathlib import Path
from fractions import Fraction
import io,os,subprocess
import numpy as np,pandas as pd
P=Path(__file__).resolve().parents[1];B=P/'build';D=P/'data';R=P/'results';M=P/'models';prev=P.parent/'ccd-p2'
q=pd.read_csv(D/'cohort.csv.gz',keep_default_na=False).set_index('row',drop=False)
def ids(name,frame,repeats=False):
    f=B/(name+'.ids')
    f.write_text(''.join(f'{r.row} {max(1,min(64,round(512/max(1,r.tests)))) if repeats else 1}\n' for r in frame.itertuples()))
    return f
def native(panel,mode,job,model=None,binary=None,loops=1):
    if binary is None:binary='pristine' if mode==0 else 'historical' if mode in (3,4,5,6) and job in ('batch','per') else 'normal'
    cmd=['taskset','-c',str(min(os.sched_getaffinity(0))),str(B/binary),str(prev/'data/input.bin'),str(panel),str(mode),job,str(model or '-'),str(loops)]
    return subprocess.check_output(cmd,text=True)
def details(frame,name,mode,model=None):
    path=ids(name,frame)
    return pd.read_csv(io.StringIO(native(path,mode,'detail',model,'pristine' if mode==0 else 'observe')),float_precision='round_trip')
def safety(df):
    z=df.join(q[['lo','hi','label','source','certified_above_tol']],on='row')
    missed=int(((z.label==1)&(z.hit!=1)).sum());late=indet=0;leads=[]
    for row in z[z.lo.ne('') & z.hit.eq(1)].itertuples():
        t=Fraction(float(row.toi));lo,hi=Fraction(row.lo),Fraction(row.hi)
        late+=int(t>hi);indet+=int(lo<t<=hi);leads.append(float(lo-t))
    return dict(missed=missed,late=late,indeterminate=indet,certified_hits=int((z.certified_above_tol.eq(1)&z.hit.eq(1)).sum()),caps=int(df.cap.sum()),overflows=int(df.overflow.sum()),exact_n=len(leads),lead_median=float(np.median(leads)) if leads else np.nan,lead_p95=float(np.quantile(leads,.95)) if leads else np.nan)
