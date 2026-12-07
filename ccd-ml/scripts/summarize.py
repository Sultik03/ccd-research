"""Summarize paired times, exact-reference quality and offline single-action regret."""
from common import *
import json,itertools
sel=json.loads((M/'selection.json').read_text())
def scores(path,f):
    with open(path) as file:lines=[s.split() for s in file]
    family,n,gate,count=map(float,lines[0]);n=int(n)
    if family==0:
        w=np.array(lines[1:],float);return np.stack([w[a,0]+sum(w[a,j+1]*f[:,j] for j in range(n)) for a in range(3)],axis=1),gate
    nodes=np.array(lines[1:],float);out=[]
    for x in f:
        i=0
        while nodes[i,0]>=0:
            feature,cut,left,right=nodes[i,:4];i=int(left if x[int(feature)]<=cut else right)
        out.append(nodes[i,-3:])
    return np.array(out),gate
runtime=[];quality=[];regrets=[];micro=[];physics=[]
for experiment,stem,folder in [('early','',M),('deep','deep-',M/'deep'),('strategy','strategy-',M/'strategy')]:
    t=pd.read_csv(R/(stem+'test-times.csv'));t=t[t['round']>0].copy();t['ms']=t.ns/t.loops/1e6
    dist=pd.read_csv(R/(stem+'test-detail.csv.gz'),float_precision='round_trip')
    for scene,g in [('pooled',t),*t.groupby('scene')]:
        a=g.pivot_table(index=['subset','round'],columns='method',values='ms',aggfunc='sum')
        for sub,z in a.groupby(level='subset'):
            for m in a.columns:
                ratios=z[m]/z.B6;vs0=z[m]/z.B0;best=z.median()[[c for c in ['B0','B3','B5','B6'] if c in z.columns]].idxmin()
                runtime.append([experiment,scene,sub,m,z[m].median(),ratios.median(),ratios.min(),ratios.max(),vs0.median(),best,(z[m]/z[best]).median()])
    base=dist[dist.method=='B0'].set_index('row')
    bcounts=dist[dist.method=='B6'].set_index('row')
    for m,group in dist.groupby('method'):
        group=group.set_index('row',drop=False);ref=base.loc[group.index]
        if m=='B6':assert group[['hit','tol','toi']].equals(ref[['hit','tol','toi']])
        for name,z in [('pooled',group),*list(group.groupby(q.loc[group.index,'scene']))]:
            a=safety(z.reset_index(drop=True));v=q.loc[z.index];r=ref.loc[z.index]
            exact=(v.lo!='');pairs=(z.hit==1)&(r.hit==1)
            leads=(r.toi[pairs & exact]-z.toi[pairs & exact])
            tests=bcounts.loc[z.index,'tests'].sum() if m=='B0' else z.tests.sum()
            splits=bcounts.loc[z.index,'splits'].sum() if m=='B0' else z.splits.sum()
            quality.append(dict(experiment=experiment,scene=name,method=m,n=len(z),label_pos=int(v.label.sum()),label_neg=int((v.label==0).sum()),negative_hits=int(((v.label==0)&(z.hit==1)).sum()),certified_n=int(v.certified_above_tol.sum()),bool_changes=int((z.hit!=r.hit).sum()),changed_tois=int((z.toi[pairs]!=r.toi[pairs]).sum()),worse_lead_gt_tol=int((leads>1e-6).sum()),max_worse_lead=max(0.,leads.max()) if len(leads) else np.nan,relaxed=int((z.tol>1e-6).sum()),tests=int(tests),splits=int(splits),depth=int((bcounts if m=='B0' else group).loc[z.index,'depth'].max()),opportunities=int(z.eligible.sum()),axis_changes=int(z.changed.sum()),**a))
    if experiment!='strategy':
        md=pd.read_csv(R/(stem+'micro.csv'));md=md[md['round']>0];md['per']=md.ns/md.n
        for m,g in md.groupby('model'):
            d=g.pivot(index='round',columns='task',values='per')
            micro.append([experiment,m,*[d[k].median() for k in range(4)],*(d[k].sub(d[0]).median() for k in [1,2,3])])
    for part in ['train','valid','test']:
        df=pd.read_csv(R/(('deep-' if experiment=='deep' else '')+'states-'+part+'.csv.gz'),float_precision='round_trip')
        raw=df[['cost0','cost1','cost2']].to_numpy();idx=np.arange(len(df));f=df[[f'f{i}' for i in range(10)]].values
        if experiment=='strategy':
            actions=df[['base','smear','look']].to_numpy();cost=raw[idx[:,None],actions];base_action=np.zeros(len(df),int);mask=np.full(len(df),7)
        else:cost=raw;base_action=df.base.to_numpy();mask=df['mask'].to_numpy()
        baseline=cost[idx,base_action];best=np.where(cost>0,cost,np.inf).min(axis=1)
        candidates={'default':base_action}
        if experiment=='early':candidates.update(smear=df.smear.to_numpy(),look=df.look.to_numpy())
        for path in sorted(folder.glob('*.model')):
            preds,threshold=scores(path,f);preds=np.where(mask[:,None]&(1<<np.arange(3)),preds,np.inf)
            choice=preds.argmin(axis=1);choice=np.where(preds[idx,base_action]-preds[idx,choice]>threshold,choice,base_action);candidates[path.stem]=choice
        for name,choice in candidates.items():
            outcome=cost[idx,choice];assert np.all(outcome>0)
            regrets.append([experiment,part,name,len(df),int(df.row.nunique()),float(np.mean(outcome==best)),float(np.mean(choice!=base_action)),float(np.mean(outcome-best)),float(np.mean(baseline-best)),float(np.sum(baseline-outcome)/sum(baseline)),int(np.sum(outcome))])
        if experiment=='early' and part=='test':
            mm=pd.read_csv(R/'micro.csv')
            for name,k in candidates.items():
                v=mm[(mm.model==name)&(mm.task==2)]
                if len(v):assert np.allclose(v.checksum/v.n,k.mean(),rtol=1e-12,atol=1e-12)
        if experiment!='strategy':
            physics.append(dict(experiment=experiment,part=part,states=len(df),queries=df.row.nunique(),multi=int(np.sum((mask&(mask-1))!=0)),ties=int(((cost==best[:,None]).sum(axis=1)>1).sum()),max_event=int(df.event.max()),teacher_matches=int((df.teacher==df.look).sum()),unique_earlier_base_best=float(np.mean(baseline==best))))
pd.DataFrame(runtime,columns='experiment scene subset method ms ratio_B6 min_B6 max_B6 ratio_B0 best_fixed ratio_best_fixed'.split()).to_csv(R/'runtime-summary.csv',index=False)
pd.DataFrame(quality).to_csv(R/'quality-summary.csv',index=False)
pd.DataFrame(regrets,columns='experiment split method states queries best_action_accuracy override_fraction mean_test_regret default_mean_regret fraction_tests_saved total_cost'.split()).to_csv(R/'action-regret.csv',index=False)
pd.DataFrame(micro,columns='experiment model harness_ns features_ns inference_ns joint_ns net_features net_inference net_joint'.split()).to_csv(R/'overhead-summary.csv',index=False)
pd.DataFrame(physics).to_csv(R/'label-coverage.csv',index=False)
# Per-query timer quantiles across the stable median timings of sampled held-out queries.
p=pd.read_csv(R/'test-per-query-times.csv.gz');p=p[p['round']>0].copy();p['us']=p.ns/p.repeats/1000
per=p.groupby(['scene','method','row']).us.median().reset_index().join(q[['label','hard']],on='row')
quant=[]
for group,g in [('all',per),('positive',per[per.label==1]),('negative',per[per.label==0]),('hard',per[per.hard])]:
    for name,z in g.groupby('method'):
        quant.append([group,name,len(z),z.us.sum(),*z.us.quantile([.5,.95,.99])])
pd.DataFrame(quant,columns='population method n sum_us median_us p95_us p99_us'.split()).to_csv(R/'query-runtime-quantiles.csv',index=False)
t=pd.read_csv(R/'tape-times.csv');t=t[t['round']>0].copy();t['ns_adj']=t.ns/t.loops
tapes=[]
for name,g in [('pooled',t[t.scene.isin(q[q.part=='test'].scene)]),*t.groupby('scene')]:
    a=g.pivot_table(index='round',columns='mode',values='ns_adj',aggfunc='sum')
    bytes_=g[g['mode']==11].groupby('round').tape_bytes.sum();s=a[11]/a[6]
    tapes.append([name,s.median(),s.min(),s.max(),(a[11]/a[0]).median(),(a[5]/a[6]).median(),int(bytes_.median()),((a[6]-a[11])/bytes_.replace(0,np.nan)).median()])
pd.DataFrame(tapes,columns='scene replay_over_B6 min_ratio max_ratio replay_over_B0 B5_over_B6 decisions budget_ns_per_decision'.split()).to_csv(R/'replay-summary.csv',index=False)
