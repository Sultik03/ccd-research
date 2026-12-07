"""Recompute the final CCD paper numbers. Arguments: archive evidence directory, original cohort CSV.gz, output directory."""
import sys, json
from pathlib import Path
from fractions import Fraction
import numpy as np
import pandas as pd
A=Path(sys.argv[1]); C=pd.read_csv(sys.argv[2],keep_default_na=False).set_index('row')
O=Path(sys.argv[3]); O.mkdir(parents=True,exist_ok=True); R=A
def save(df,name):
    pd.DataFrame(df).to_csv(O/(name+'.csv'),index=False)
def as_times(f):
    t=pd.read_csv(f);assert not t.duplicated(['round','scene','method']).any()
    t=t[t['round']>0].copy();t['time']=t.ns/t.loops
    return t
def stats(x):
    x=np.asarray(x)
    return dict(median=np.median(x),q25=np.quantile(x,.25),q75=np.quantile(x,.75),mn=min(x),mx=max(x),wins=int((x<1).sum()),rounds=len(x))
def formats(df):return df.round(4).to_string(index=False)
def parse(t):
    t=t.copy(); t[['sc','part']]=t.scene.str.split('|',expand=True);return t
def groups(t):
    for sub,z in t.groupby('part'):
        for name,g in [('pooled',z),('NYU',z[z.sc!='golf-ball']),*z.groupby('sc')]:
            yield sub,name,g
def wide(g):
    count=g.groupby('method').size()
    assert count.nunique()==1
    return g.groupby(['round','method']).time.sum().unstack()
def compare(t,sel,refs):
    out=[]
    for sub,name,g in groups(t):
        a=wide(g)
        for ref in refs:
            for pol in a:
                out.append(dict(subset=sub,scene=name,method=pol,ref=ref,ms=np.median(a[pol])/1e6,**stats(a[pol]/a[ref])))
    return pd.DataFrame(out)
test=C[C.part=='test']
d=pd.read_csv(R/'e6-test-detail.csv.gz',float_precision='round_trip').merge(test.reset_index(),on='row',suffixes=('','_cohort'),validate='many_to_one')
from frozen import selection
_,selected_record=selection()
ML='live:lite/'+Path(selected_record['path']).name
assert ML in set(d.method)
d.method=d.method.replace({ML:'selected','B5-exact-teacher':'teacher','smear-B3':'smear'})
assert not d.duplicated(['row','method']).any()
ref=d[d.method=='B6'].set_index('row')
work=[]; safety=[]
for name,g in [('pooled',d),*d.groupby('scene')]:
    for sub,k in [('full',g),('hard',g[g.hard])]:
        for method,v in k.groupby('method'):
            b=ref.loc[v.row]
            x=v.loc[v.lo!=''].copy(); only=x[x.hit==1]
            times=[Fraction(float(t)) for t in only.toi]
            l=[Fraction(q) for q in only.lo]; h=[Fraction(q) for q in only.hi]
            leads=np.array([float(i-t) for i,t in zip(l,times)])
            diff=b.loc[only.row,'toi'].to_numpy()-only.toi.to_numpy()
            work.append(dict(scene=name,subset=sub,method=method,n=len(v),tests=v.tests.sum(),splits=v.splits.sum(),test_ratio=v.tests.sum()/b.tests.sum(),split_ratio=v.splits.sum()/b.splits.sum(),eligible=v.eligible.sum(),changed=v.changed.sum()))
            both=(b.hit.to_numpy()==1)&(v.hit.to_numpy()==1)
            eps=1e-6
            safety.append(dict(scene=name,subset=sub,method=method,n=len(v),positive=v.label.sum(),miss=((v.label==1)&(v.hit!=1)).sum(),negative=(v.label==0).sum(),fp=((v.label==0)&(v.hit==1)).sum(),cert=v.certified_above_tol.sum(),cert_hits=((v.certified_above_tol==1)&(v.hit==1)).sum(),
                late=sum(t>hi for t,hi in zip(times,h)),indet=sum(lo<t<=hi for t,lo,hi in zip(times,l,h)),exact=len(l),lead_p50=np.median(leads) if len(l) else np.nan,lead_p95=np.quantile(leads,.95) if len(l) else np.nan,lead_max=max(leads) if len(l) else np.nan,
                earlier_gt1e6=(diff>eps).sum(),later_gt1e6=(diff< -eps).sum(),largest_extra_lead=max(diff) if len(l) else np.nan,largest_tightening=-min(diff) if len(l) else np.nan,
                lost=((v.hit.to_numpy()==0)&(b.hit.to_numpy()==1)).sum(),gained=((v.hit.to_numpy()==1)&(b.hit.to_numpy()==0)).sum(),shared_toi_changes=(v.toi.to_numpy()[both]!=b.toi.to_numpy()[both]).sum(),
                cap=v.cap.sum(),overflow=v.overflow.sum(),rejected=(v.hit<0).sum(),tol_gt=(v.tol>eps).sum(),max_tol=v.tol.max()))
work=pd.DataFrame(work);safety=pd.DataFrame(safety)
save(work,'work');save(safety,'quality')
print('Work',formats(work[work.scene=='pooled']),sep='\n')
print('Safety',formats(safety[(safety.subset=='full')&((safety.scene=='pooled')|(safety.method=='selected'))]),sep='\n')
t=parse(as_times(R/'e12-test-times.csv'));sel='selected:'+selected_record['id'];assert sel in set(t.method)
t.method=t.method.replace({sel:'selected'});tape='tape(not deployable)'
comp=compare(t,'selected',['B6','B0','B6-codex','fast-teacher','B5-live'])
save(comp,'archive-paired')
print('Timing',formats(comp[(comp.method=='selected')&((comp.ref=='B6')|((comp.scene=='pooled')&(comp.ref=='B0')))]),sep='\n')
ag=pd.read_csv(R/'e12-test-summary.csv');ag.method=ag.method.replace({sel:'selected'});chk=ag.merge(comp[comp.ref=='B6'],on=['subset','scene','method'],suffixes=('_reported',''))
assert len(chk)==len(ag) and max(abs(chk[f]-chk[f+'_reported']).max() for f in ['median','q25','q75'])<1e-12
budget=[];checks=[]
for sub,scene,g in groups(t):
    a=wide(g);ns=g[g.method==tape].groupby('round').tape_bytes.sum();assert ns.nunique()==1
    S=int(ns.iloc[0]); ge=d if scene=='pooled' else d[d.scene!='golf-ball'] if scene=='NYU' else d[d.scene==scene]
    if sub=='hard':ge=ge[ge.hard]
    G=ge.groupby('method'); N=G.tests.sum(); assert S==G.splits.sum()['teacher']
    dN=N['B6']-N['teacher']
    gross=(a.selected-a[tape])/S
    budget.append(dict(subset=sub,scene=scene,S=S,learned_split=G.splits.sum()['selected'],learned_calls=G.eligible.sum()['selected'],
        B6_ms=np.median(a.B6)/1e6,ML_ms=np.median(a.selected)/1e6,golf_or_scene_share=np.median(a.B6/wide(t[t.part==sub]).B6),
        saved_per_split=dN/S,default_ns_per_box=np.median(a.B6)/N['B6'],product=(dN/S)*(np.median(a.B6)/N['B6']),
        tape_budget=np.median((a.B6-a[tape])/S),net_ml=np.median((a.selected-a.B6)/S),gross_paired=np.median(gross),fast_gross=np.median((a['fast-teacher']-a[tape])/S),
        fast_net=np.median((a['fast-teacher']-a.B6)/S),work_recovery=(N['B6']-N['selected'])/dN))
    if scene not in ('pooled','NYU'):
        for label,method in [('B6','B6'),('B0','B6'),('B6-codex','B6'),('selected','selected'),(tape,'teacher'),('fast-teacher','teacher'),('B5-live','teacher')]:
            vv=ge[ge.method==method];gr=g[g.method==label]
            hits=(vv.hit==1).sum();su=vv.loc[vv.hit==1,'toi'].sum()
            checks.append((max(abs(gr.hits/gr.loops-hits)),max(abs(gr.checksum/gr.loops-su))))
assert np.max(checks)<1e-9
save(budget,'budget');print('Budget',formats(pd.DataFrame(budget)),sep='\n')
for file,refname in [('e1-headroom-times','B6-final'),('e1b-tapecontrol-times','B6-final'),('e7-overhead-r0d6','B6'),('e11-select-valid-times','B6')]:
    y=as_times(R/(file+'.csv')); a=wide(y)
    for refname in ([refname,'tape-default'] if file.startswith('e1b') else [refname]):
        rr=pd.DataFrame([dict(method=m,ref=refname,**stats(a[m]/a[refname])) for m in a]);save(rr,file+'-'+refname); print(file,formats(rr[['method','median','mn','mx','rounds']]),sep='\n')
    if file.startswith('e7'):
        S=y[y.method=='tape'].groupby('round').tape_bytes.sum()
        for pair in [('tape+features+tree','tape'),('live-tree','tape+features+tree')]:
            f=(a[pair[0]]-a[pair[1]])/S;print('E7 paired ns',pair,np.quantile(f,[.25,.5,.75]))
print('old early E1 exposures',C[C.headroom_sample].groupby(['part','scene']).size().to_dict())
if (O/'replication-times.csv').exists():
    r=parse(as_times(O/'replication-times.csv'));co=compare(r,'selected',['B6','B3','B5','B6-AA']);save(co,'independent-paired')
    print('Second host',formats(co[(co.ref=='B6')&((co.scene=='pooled')|((co.method=='selected')&(co.scene=='golf-ball')))]),sep='\n')
