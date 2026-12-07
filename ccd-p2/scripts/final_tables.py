from pathlib import Path
import numpy as np,pandas as pd
from fractions import Fraction as F
P=Path(__file__).resolve().parents[1];r=P/'results'
read=lambda f:pd.read_csv(f,float_precision='round_trip')
q=pd.read_csv(P/'data/metadata.csv',keep_default_na=False).set_index('row')
sep=read(r/'separation.csv').set_index('row').iloc[:,0]
b=read(r/'confirm-times.csv')
assert len(b)==240 and not b.duplicated(['round','group','scene','mode']).any()
b=b[b['round']>0];out=[]
for g,z in b.groupby('group'):
    for scene,frame in [('ALL',z)]+list(z.groupby('scene')):
        times=frame.pivot_table(index='round',columns='mode',values='ns',aggfunc='sum')
        for mode in [0,3,5]:
            ratio=times[mode]/times[0]
            out.append(dict(source=g,scene=scene,mode=mode,n=frame[frame['round'].eq(1)&frame['mode'].eq(mode)].n.sum(),median_ms=np.median(times[mode])/1e6,median_ratio=np.median(ratio),min_ratio=ratio.min(),max_ratio=ratio.max()))
pd.DataFrame(out).to_csv(r/'confirm-time-summary.csv',index=False)
quality=[]
base=read(r/'confirm-0.csv').set_index('row')
for m in [0,3,5,6]:
    a=read(r/f'confirm-{m}.csv').set_index('row').join(q)
    for g,z in a.groupby('source'):
        late=amb=0;err=[]
        for h in z[(z.lo!='')&(z.hit==1)].itertuples():
            lo,hi=F(h.lo),F(h.hi);output=F.from_float(h.toi)
            late+=output>hi;amb+=lo<output<=hi;err.append(float((lo+hi)/2-output))
        cert=z[z.index.map(sep).fillna(0)==1]
        quality.append(dict(mode=m,source=g,n=len(z),positive=z.label.sum(),FN=(z.hit<z.label).sum(),negative_hits=(z.hit>z.label).sum(),reference=(z.lo!='').sum(),late=late,ambiguous=amb,cap=z.cap.sum(),overflow=z.overflow.sum(),tests=z.tests.sum(),splits=z.splits.sum(),different_toi=(base.loc[z.index].toi!=z.toi).sum(),p95_lead=np.quantile(err,.95) if err else np.nan,certified=len(cert),cert_hits=cert.hit.sum(),max_axis_depth=z.axis_depth.max(),teacher_disagreements=z.disagree.sum(),score_differences=z.score_diff.sum()))
pd.DataFrame(quality).to_csv(r/'confirm-quality.csv',index=False)
