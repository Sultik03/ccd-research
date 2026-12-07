"""Recheck frozen public outputs and finalist safety; no fitting or timed runs."""
import argparse
from fractions import Fraction
import io
import os
import shutil
import subprocess
import tempfile
import numpy as np
import pandas as pd
from frozen import PUB,REPO,selection,run,require,Path

def read(data):
    return pd.read_csv(io.BytesIO(data),float_precision='round_trip')

def compare(actual,reference,cols):
    a=actual.set_index('row').sort_index();b=reference.set_index('row').sort_index()
    require(a.index.is_unique and b.index.is_unique,'duplicate query')
    pd.testing.assert_frame_equal(a[cols],b[cols],check_exact=True,check_dtype=False)

def safety(rows,cohort,fallback):
    d=rows.merge(cohort,on='row',validate='one_to_one')
    require(len(d)==2849 and len(cohort)==2849,'incomplete validation')
    exact=d[d.lo!='']
    lo=[Fraction(v) for v in exact.lo];hi=[Fraction(v) for v in exact.hi]
    t=[Fraction(float(v)) for v in exact.toi]
    lead=[float(l-a) for l,a in zip(lo,t)]
    z=d[d.id.isin(fallback)]
    return dict(n=len(d),positive=int(d.label.sum()),exact=len(t),cert=int(d.certified_above_tol.sum()),
                fallback0=int(((z.hit==1)&(z.toi==0)).sum()),miss=int(((d.hit!=1)&(d.label==1)).sum()),
                late=sum(a>h for a,h in zip(t,hi)),indeterminate=sum(l<a<=h for l,a,h in zip(lo,t,hi)),
                cert_hits=int(((d.hit==1)&(d.certified_above_tol==1)).sum()),caps=int(d.cap.sum()),overflow=int(d.overflow.sum()),
                invalid=int((~d.hit.isin([0,1])).sum()),tol_violations=int((~np.isfinite(d.tol)|(d.tol>1e-6)).sum()),
                lead_p50=np.median(lead),lead_p95=np.quantile(lead,.95))

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('build',type=Path);p.add_argument('data',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
    out=a.out.resolve();require(not out.is_relative_to(REPO),'external output required');out.mkdir(parents=True,exist_ok=True)
    binary=a.build/'final/observe';inp=a.data/'input.bin'
    cohort=pd.read_csv(a.data/'cohort.csv.gz',keep_default_na=False)
    frozen=pd.read_csv(REPO/'ccd-ml/data/splits.csv.gz',keep_default_na=False)
    pd.testing.assert_frame_equal(cohort[frozen.columns],frozen,check_exact=True)
    records,selected=selection();fallback=set((PUB/'config/initial-contact-ids.txt').read_text().splitlines())
    saved=PUB/'evidence/archive';summaries=[]
    for part in ['valid','test']:
        z=cohort[cohort.part==part]
        ids=out/(part+'.ids');ids.write_text(''.join(f'{i}\n' for i in z.row))
        ref=pd.read_csv(saved/f'e6-{part}-detail.csv.gz',float_precision='round_trip')
        policies=[('B6',6,None),('smear-B3',3,None),('B5-exact-teacher',30,None)]
        models=records.values() if part=='valid' else [selected]
        for r in models:policies.append(('live:lite/'+Path(r['path']).name,r['mode'],r))
        for key,mode,model in policies:
            d=read(run(binary,inp,ids,'detail',model,mode))
            expected=ref[ref.method==key]
            if len(expected):
                compare(d,expected,list(d.columns.drop('row')))
            else:
                require(part=='valid' and model is not None,'missing frozen detail')
            if part=='valid' and (model or key=='B6'):
                stats=safety(d,z,fallback)
                require(stats['exact']==524 and stats['fallback0']==23 and stats['positive']==524,'bad validation reference count')
                summaries.append(dict(method=model['id'] if model else key,**stats))
        if part=='test':
            old=pd.read_csv(REPO/'ccd-ml/results/test-detail.csv.gz',float_precision='round_trip')
            early=REPO/'ccd-ml/models/tree-10-gate.model'
            for name,mode,model in [('B0',0,'-'),('B5',5,'-'),('B6',6,'-'),('tree-10-gate',8,early)]:
                exe=a.build/'ccd-ml/build'/('pristine' if mode==0 else 'observe')
                d=read(subprocess.check_output([exe,inp,ids,str(mode),'detail',model,'1']))
                compare(d,old[old.method==name],['hit','toi','tol','tests','splits','changed'])
    table=pd.DataFrame(summaries)
    fail=['miss','late','indeterminate','cert_hits','caps','overflow','invalid','tol_violations']
    table['eligible']=table[fail].eq(0).all(axis=1)&(table.lead_p95<=table.loc[table.method=='B6','lead_p95'].item()+1e-6)
    require(table[table.method==selected['id']].eligible.item(),'frozen winner fails safety')
    times=pd.read_csv(saved/'e11-select-valid-times.csv').query('round>0').copy()
    times['time']=times.ns/times.loops
    b=times.groupby(['round','method']).time.sum().unstack()
    eligible=table[(table.method!='B6')&table.eligible].method.tolist()
    med=b[eligible].div(b.B6,axis=0).median()
    require(med.idxmin()==selected['id'],'historical ranking differs after safety filter')
    table['validation_ratio']=table.method.map(med.to_dict()|{'B6':1.})
    table.to_csv(out/'finalist-safety.csv',index=False)
    ids=out/'all.ids';ids.write_text(''.join(f'{i}\n' for i in cohort.row))
    require(run(a.build/'final/normal',inp,ids,'verify',mode=30).strip()==b'19233,4330726,0','teacher mismatch')
    # A neutral filename must have exactly the same policy outputs.
    with tempfile.TemporaryDirectory(dir=out) as t:
        renamed=Path(t)/'parameters.data';shutil.copyfile(PUB/selected['path'],renamed)
        other=dict(selected,path=str(renamed))
        compare(read(run(binary,inp,out/'valid.ids','detail',other)),ref_valid(selected,saved),['hit','toi','tol','tests','splits','eligible','changed'])
    print('All detail checks, historical baselines, teacher records, finalist checks and rename check passed.')
def ref_valid(sel,saved):
    d=pd.read_csv(saved/'e6-valid-detail.csv.gz',float_precision='round_trip')
    return d[d.method=='live:lite/'+Path(sel['path']).name]
if __name__=='__main__':main()
