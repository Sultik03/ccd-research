"""Aggregate the measured outputs and check cross-build and reference consistency."""
from pathlib import Path
import csv,json,math
from fractions import Fraction as F
import numpy as np
import pandas as pd
K=Path(__file__).resolve().parent;R=K/'results'
read=lambda n:pd.read_csv(R/(n+'.csv'),float_precision='round_trip')
q=read('queries'); main=q.group=='main'; hold=q.scene.isin(['cloth-ball','puffer-ball','rod-twist'])
raw={m:read('count_'+m) for m in ['base','rt','ru','rv','look','time2','space2','bound']}
b=raw['base'];orig=read('original_base'); hard=main & (b.nodes>=128);heldhard=hard&hold
groups={'main':main,'heldhard':heldhard,'stress':q.group=='stress','contact':q.group=='contact'}
assert q.id.is_unique and np.array_equal(orig.row,np.arange(len(q)))
assert np.array_equal(b[['hit','toi','tol']],orig[['hit','toi','tol']])
assert all(np.array_equal(a.row,orig.row) for a in raw.values())
batch=read('batches');assert len(batch)==112
for (group,build,mode),g in batch.groupby(['group','build','mode']):
    assert len(g)==8 and g.hits.nunique()==1 and g.queries.nunique()==1
    expected=raw.get(mode,orig)
    assert int(g.hits.iloc[0])==int(expected[groups[group]].hit.sum())
def pct(a):return [float(x) for x in np.quantile(a,[0,.5,.95,.99,1])]
def triple(a):return list(map(float,[np.min(a),np.median(a),np.max(a)]))
def errors(a,mask):
    return {'fn':int((a.hit[mask]<q.label[mask]).sum()),'fp':int((a.hit[mask]>q.label[mask]).sum())}
out={};bench=[]; oracle=[]
rootbest=pd.concat([raw[m].nodes for m in ['base','rt','ru','rv']],axis=1).min(axis=1)
look=raw['look']
out['work']={}
for name,mask in groups.items():
    z=b[mask];w=orig[mask]
    out['work'][name]=dict(n=int(mask.sum()),positive=int(q[mask].label.sum()),nodes=int(z.nodes.sum()),splits=int(z.splits.sum()),
        depth=pct(z.depth),queue=pct(z.queue),work=pct(z.nodes),ns=pct(w.ns),hard=int((z.nodes>=128).sum()),
        hardshare=float(z[z.nodes>=128].nodes.sum()/z.nodes.sum()),top1=float(z.nodes.nlargest(math.ceil(len(z)*.01)).sum()/z.nodes.sum()),top10=float(z.nodes.nlargest(math.ceil(len(z)*.1)).sum()/z.nodes.sum()),**errors(b,mask))
    if name not in ['main','heldhard']:continue
    bt=batch[(batch['group']==name)&(batch['round']>0)].pivot(index='round',columns=['build','mode'],values='ns')
    for build,mode in bt:
        rel=triple(bt[build,mode]/bt['original','base'])
        a=raw.get(mode)
        bench.append(dict(group=name,build=build,mode=mode,seconds=np.median(bt[build,mode])*1e-9,ratio=rel[1],min=rel[0],max=rel[2],work_ratio=a[mask].nodes.sum()/z.nodes.sum() if a is not None else None))
    rep=read('replay_'+name).query('round>0').pivot(index='round',columns='mode',values='ns')
    # Induction-based relaxed lower bound conditional on returning baseline's Boolean.
    lower=np.where(z.hit==1,raw['bound'][mask].lower_yes,raw['bound'][mask].lower_no)
    assert np.all(lower<=z.nodes)
    oracle.append(dict(group=name,root_saving=1-rootbest[mask].sum()/z.nodes.sum(),root_wins=int((rootbest[mask]<z.nodes).sum()),
        unrestricted_ceiling=1-lower.sum()/z.nodes.sum(),look_saving=1-look[mask].nodes.sum()/z.nodes.sum(),probes=int(look[mask].probes.sum()),look_splits=int(look[mask].splits.sum()),
        replay=triple(rep[1]/rep[0]),replay_shadow=triple(rep[2]/rep[0]),
        shadow_over_ns=triple((bt['policy','shadow']-bt['policy','base'])/z.splits.sum()),
        replay_budget_ns=float(np.median((.9*rep[0]-rep[1])/look[mask].splits.sum()))))
pd.DataFrame(bench).to_csv(R/'timing_summary.csv',index=False)
out['oracle']=oracle
arc=read('archives')
# Frame-cluster bootstrap conditional on these scenes and their sample sizes.
x=q[main][['scene','frame']].copy()
x['base']=b[main].nodes;x['look']=look[main].nodes;x['root']=rootbest[main]
perframe=x.groupby(['scene','frame'])[['base','look','root']].sum()
rng=np.random.default_rng(98713)
reps=np.zeros((2000,3))
for s in x.scene.unique():
    g=perframe.loc[s].to_numpy();reps+=g[rng.integers(len(g),size=(2000,len(g)))].sum(axis=1)
out['bootstrap']={k:list(np.quantile(1-reps[:,j]/reps[:,0],[.025,.975])) for j,k in [(1,'look'),(2,'root')]}
out['weighted_look']=1-sum(arc.set_index('scene').queries[s]*v.look.mean() for s,v in x.groupby('scene'))/sum(arc.set_index('scene').queries[s]*v.base.mean() for s,v in x.groupby('scene'))
times={}
for r in csv.DictReader((R/'times_reference.csv').open()):
    if r['status']=='ok':times[r['id']]=(F(r['lower']),F(r['upper']))
degen={r['id']:(F(r['lo']),F(r['hi'])) for r in csv.DictReader((R/'fallback_exact.csv').open()) if r['status']=='hit'}
for k,(lo,hi) in degen.items():
    if k in times: assert lo<=times[k][1] and times[k][0]<=hi
    times[k]=(lo,hi)
qmap=q.reset_index(drop=True)
assert set(times)==set(q[(q['group'].isin(['main','contact']))&(q.label==1)].id)
spot=0
for r in csv.DictReader((R/'exact_spot.csv').open()):
    if r['check']=='true':
        l,h=times[r['id']];assert l<=F(r['hi']) and F(r['lo'])<=h and r['published']=='1'
    elif r['check']=='false':assert r['published']=='0'
    else:assert r['id'] in degen and r['published']=='1'
    spot+=1
out['exact_spots']=spot
comp=[]
def reference(name,df):
    early=[]; late=0;overlap=0;miss=0;worst=0
    for r in df.itertuples():
        key=qmap.id.iat[r.row]
        if key not in times:continue
        if not r.hit:miss+=1;continue
        lo,hi=times[key];t=F.from_float(r.toi)
        late+=int(t>hi);overlap+=int(lo<t<=hi);worst=max(worst,float(t-hi))
        early.append(float((lo+hi)/2-t))
    comp.append(dict(method=name,reference=len(early)+miss,miss=miss,late=late,indeterminate=overlap,worst_late=worst,median_lead=np.median(early),p95_lead=np.quantile(early,.95),max_lead=max(early)))
for m in ['base','rt','ru','rv','time2','space2','look']:
    reference(m,raw[m])
reference('bfs',read('original_bfs'))
for m in ['base','look','space2','time2']:
    reference('cap8_'+m,read('cap8_'+m));reference('paper_'+m,read('paper_'+m))
sc=read('scales')
for (ex,paper),g in sc.groupby(['exp','paper_filter']):reference(f'scale_{ex}_paper{paper}',g)
pd.DataFrame(comp).to_csv(R/'toi_summary.csv',index=False)
out['controls']={}
for m in ['base','rt','ru','rv','time2','space2','look']:
    a=raw[m];out['controls'][m]=dict(**errors(a,main),fp_stress=int((a.hit[q.group=='stress']>q.label[q.group=='stress']).sum()),cap=int(a.cap.sum()),overflow=int(a.overflow.sum()),changed_toi_main=int(((a.toi!=b.toi)&main).sum()),changed=int(a.changed[main].sum()))
out['paper_diff']={m:int((read('paper_'+m)[['hit','toi','tol','nodes']].ne(raw[m][['hit','toi','tol','nodes']]).any(axis=1)).sum()) for m in ['base','look','time2','space2']}
o=read('other_queries').join(read('other_count_base'))
out['secondary']=dict(n=len(o),positive=int(o.label.sum()),one=int((o.nodes==1).sum()),hard=int((o.nodes>=128).sum()),nodes=pct(o.nodes),hard_work=float(o[o.nodes>=128].nodes.sum()/o.nodes.sum()),fn=int((o.hit<o.label).sum()),fp=int((o.hit>o.label).sum()))
micro=read('micro').query('round>0');out['micro']={str(int(k)):triple(g.ns/g.calls) for k,g in micro.groupby('mode')}
s=read('root_scores')[main];z=s[s.t>=0]
out['surrogate']=dict(n=len(z),illegal=int((s.t<0).sum()),t=z.t.mean(),base=z.base_score.mean(),oracle=z.best_score.mean(),base_all=s.base_score.mean(),oracle_all=s.best_score.mean())
# Complete population and exact cross-check of every sampled trace.
cols=['frame','index','label','hit','nodes','splits','depth','queue','cap','overflow']
c=pd.read_csv(R/'census.csv.gz',dtype={'scene':'category',**{k:'int32' for k in cols}},float_precision='round_trip')
sel=q[q.group!='stress'].copy();sel.frame=sel.frame.astype(int);sel['row']=sel.index
cmp=sel.merge(c,on=['scene','frame','index'],validate='one_to_one',suffixes=('_sample','_full')).sort_values('row')
assert (cmp.label_sample==cmp.label_full).all()
assert np.array_equal(cmp[['hit','toi','tol','nodes','splits','depth','queue','cap','overflow']], b.loc[cmp.row,['hit','toi','tol','nodes','splits','depth','queue','cap','overflow']])
def census(g):
    hard=g.nodes>=128
    return dict(n=len(g),pos=int(g.label.sum()),neg=int((g.label==0).sum()),fp=int((g.hit>g.label).sum()),fn=int((g.hit<g.label).sum()),hard=int(hard.sum()),hard_work=float(g.nodes[hard].sum()/g.nodes.sum()),nodes=int(g.nodes.sum()),splits=int(g.splits.sum()),p50=g.nodes.median(),p95=g.nodes.quantile(.95),p99=g.nodes.quantile(.99),max=g.nodes.max(),depth_p50=g.depth.median(),depth_p95=g.depth.quantile(.95),depth_max=g.depth.max(),queue_max=g.queue.max(),cap=g.cap.sum(),overflow=g.overflow.sum(),top1_work=float(g.nodes.nlargest(math.ceil(.01*len(g))).sum()/g.nodes.sum()))
full=[dict(scene=s,**census(g)) for s,g in c.groupby('scene',observed=True)]
full.append(dict(scene='All',**census(c)));pd.DataFrame(full).to_csv(R/'census_summary.csv',index=False)
assert len(c)==arc.queries.sum() and c.label.sum()==arc.true.sum()
out['duplicates']={'primary_extra':int(q[main].geometry_sha256.duplicated().sum()),'cross_scene':int((q[main].groupby('geometry_sha256').scene.nunique()>1).sum())}
(R/'summary.json').write_text(json.dumps(out,indent=2,default=lambda v:v.item()))
