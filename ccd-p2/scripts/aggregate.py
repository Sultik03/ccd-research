from pathlib import Path
from fractions import Fraction as F
import pandas as pd,numpy as np
import csv,json,sys
p=Path(__file__).resolve().parents[1];R=p/'results'
read=lambda f:pd.read_csv(f,float_precision='round_trip')
q=pd.read_csv(p/'data/metadata.csv',keep_default_na=False).set_index('row')
q['requested_tol']=np.fromfile(p/'data/input.bin','<f8').reshape(-1,28)[:,24]
sep=read(R/'separation.csv').set_index('row').iloc[:,0]
def calc(z):
    valid=z[z.admitted==1]
    known=valid[valid.lo!='']
    leads=[];late=amb=miss=0
    for r in known.itertuples():
        if not r.hit:miss+=1;continue
        lo,hi=F(r.lo),F(r.hi);t=F.from_float(r.toi)
        late+=t>hi;amb+=lo<t<=hi;leads.append(float((lo+hi)/2-t))
    cert=valid[valid.index.map(sep).fillna(0)==1]
    return dict(n=len(z),rejected=int((z.admitted==0).sum()),positives=int((valid.label==1).sum()),
        fn=int((valid.hit<valid.label).sum()),label_neg_hits=int((valid.hit>valid.label).sum()),
        certified=len(cert),cert_hits=int(cert.hit.sum()),root_refs=len(known),ref_miss=miss,late=late,unresolved=amb,
        zero_toi=int(((valid.hit==1)&(valid.toi==0)).sum()),median_lead=np.median(leads) if leads else np.nan,
        p95_lead=np.quantile(leads,.95) if leads else np.nan,max_lead=max(leads,default=np.nan),
        changed_requested_tol=int((valid.tol!=valid.requested_tol).sum()),max_outtol=valid.tol.max())
def outcome_diff(a,b):
    take=a.admitted==1
    return {k+'_diff':int((a.loc[take,k]!=b.loc[take,k]).sum()) for k in ['hit','toi','tol']}
def merge(fn):return read(fn).set_index('row').join(q,validate='one_to_one')
records=[]
base=merge(R/'audit-paper.csv')
for name in ['auto','paper','scene','lin50','lin64','defaultflags']:
    a=merge(R/f'audit-{name}.csv')
    for g,z in a.groupby('source'):
        records.append(dict(filter=name,source=g,**calc(z),**outcome_diff(z,base.loc[z.index])))
pd.DataFrame(records).to_csv(R/'audit-summary.csv',index=False)
base=merge(R/'policy-0.csv')
records=[];scenes=[]
for mode in range(7):
    a=merge(R/f'policy-{mode}.csv')
    for group,z in a.groupby('source'):
        c={k:int(z[k].sum()) for k in ['tests','splits','cap','overflow','zero','fallback','probes','disagree','score_diff','tied']}
        if mode==0: c={name:None for name in c}
        records.append(dict(mode=mode,source=group,**calc(z),**outcome_diff(z,base.loc[z.index]),**c,max_axis_depth=int(z.axis_depth.max()) if mode else None))
        for scene,s in z.groupby('scene'):
            scenes.append(dict(mode=mode,source=group,scene=scene,**calc(s),tests=s.tests.sum(),splits=s.splits.sum(),caps=s.cap.sum()))
pd.DataFrame(records).to_csv(R/'policies-summary.csv',index=False)
pd.DataFrame(scenes).to_csv(R/'policies-scenes.csv',index=False)
if 'time' in sys.argv:
    b=read(R/'timings.csv')
    assert len(b)==112 and not b.duplicated(['round','group','mode']).any()
    t=[]
    for group,g in b[b['round']>0].groupby('group'):
        x=g.pivot(index='round',columns='mode',values='ns')
        for k in x.columns:
            r=x[k]/x[0]
            t.append(dict(group=group,mode=k,ms=np.median(x[k])/1e6,ratio=np.median(r),min_ratio=r.min(),max_ratio=r.max(),vs_plumbing=np.median(x[k]/x[6])))
    pd.DataFrame(t).to_csv(R/'time-summary.csv',index=False)
