from common import *
from fit import fit
import json
folder=M/'deep';folder.mkdir(exist_ok=True)
def deepids(part):
    group=q[(q.part==part)&q.cost_sample]
    panel=B/('deep-'+part+'.ids');panel.write_text(''.join(f'{v.row} {v.splits}\n' for v in group.itertuples()))
    return panel
for part in ['train','valid','test']:
    raw=native(deepids(part),13,'labels',binary='deep/observe')
    df=pd.read_csv(io.StringIO(raw),float_precision='round_trip')
    cost=df[['cost0','cost1','cost2']].values
    assert (cost[np.arange(len(df)),df.base]==df.row.map(q.tests)).all()
    assert (df.teacher==df.look).all()
    df.to_csv(R/f'deep-states-{part}.csv.gz',index=False)
train=pd.read_csv(R/'deep-states-train.csv.gz',float_precision='round_trip');logs=[]
for fam in ('tree','linear'):logs.append(fit(train,fam,10,'cost',fam,[0,.03],folder))
pd.DataFrame(logs).to_csv(R/'deep-training.csv',index=False)
rng=np.random.default_rng(601320)
for phase in ['valid','test']:
    z=q[q.part==phase]; methods=['B0','B6']+(['linear','tree','linear-gate','tree-gate'] if phase=='valid' else ['features-only',*selection.values(),'B3','B5'])
    times=[];parts=[]
    def args(name,detail):
        mode={'B0':0,'B3':3,'B5':5,'B6':6,'features-only':12}.get(name,8)
        if mode in (12,8):return mode,folder/(('tree' if mode==12 else name)+'.model'),'deep/'+('observe' if detail else 'normal')
        if detail:return mode,None,'pristine' if mode==0 else 'observe'
        return mode,None,'pristine' if mode==0 else 'historical'
    for name in methods:
        mode,model,exe=args(name,True)
        a=pd.read_csv(io.StringIO(native(ids('deep-details',z),mode,'detail',model,exe)),float_precision='round_trip')
        a['method']=name;parts.append(a)
    df=pd.concat(parts,ignore_index=True); df.to_csv(R/('deep-'+phase+'-detail.csv.gz'),index=False)
    quality=pd.DataFrame([dict(method=k,**safety(v)) for k,v in df.groupby('method')]).set_index('method')
    quality.to_csv(R/('deep-'+phase+'-safety.csv'))
    for rep in range(8):
        for scene,g in z.groupby('scene'):
            sets=[('full',g)] if phase=='valid' else [('full',g),('hard',g[g.hard])]
            for subset,frame in sets:
                path=ids('deep-panel',frame.iloc[rng.permutation(len(frame))]);jobs=methods.copy();rng.shuffle(jobs)
                for name in jobs:
                    mode,model,exe=args(name,False)
                    loops=8 if g.source.iloc[0]=='older' else 1
                    ns,h,checksum,_=native(path,mode,'batch',model,exe,loops).strip().split(',')
                    ref=df[df.method==name].set_index('row').loc[frame.row]
                    assert int(h)==int(ref.hit.sum())*loops and np.isclose(float(checksum),loops*ref.loc[ref.hit==1,'toi'].sum(),rtol=1e-12,atol=1e-10)
                    times.append([rep,scene,g.source.iloc[0],subset,name,len(frame),loops,int(ns),int(h),float(checksum)])
        t=pd.DataFrame(times,columns='round scene source subset method n loops ns hits checksum'.split());t.to_csv(R/('deep-'+phase+'-times.csv'),index=False)
    if phase=='valid':
        t['time']=t.ns/t.loops
        a=t[t['round']>0].pivot(index=['scene','round'],columns='method',values='time')
        scores=a.div(a.B0,axis=0).groupby('scene').median().mean().sort_values()
        eligible=[n for n in scores.index if quality.loc[n,['missed','late','indeterminate','caps','overflows']].sum()==0 and quality.loc[n,'certified_hits']<=quality.loc['B0','certified_hits']]
        selection={s:next(n for n in eligible if n.startswith(s)) for s in ['linear','tree']}
        (folder/'selection.json').write_text(json.dumps(selection,indent=2)+'\n');scores.to_csv(R/'deep-validation-ranking.csv')
micro=[]
for name in selection.values():
    raw=native(deepids('test'),13,'micro',folder/(name+'.model'),'deep/observe',150)
    for line in raw.splitlines():
        r,j,ns,n,h=line.split(',');micro.append([name,r,j,ns,n,h])
pd.DataFrame(micro,columns='model round task ns n checksum'.split()).to_csv(R/'deep-micro.csv',index=False)
