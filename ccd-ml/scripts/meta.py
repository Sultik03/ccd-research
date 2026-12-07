from common import *
from fit import fit
import json
folder=M/'strategy';folder.mkdir(exist_ok=True)
a=pd.read_csv(R/'states-train.csv.gz',float_precision='round_trip')
cost=a[['cost0','cost1','cost2']].values.copy();idx=np.arange(len(a))
for i,k in enumerate(['base','smear','look']):a['cost'+str(i)]=cost[idx,a[k]]
a['base']=0
pd.DataFrame([fit(a,'tree',10,'strategy','strategy',[0,.03],folder)]).to_csv(R/'strategy-training.csv',index=False)
rng=np.random.default_rng(35763)
for phase in ('valid','test'):
    z=q[q.part==phase];names=['B0','B6','strategy','strategy-gate'] if phase=='valid' else ['B0','B6','B3','B5',winner]
    rows=[];detail=[]
    def args(name,detail):
        if name in ('B0','B6','B3','B5'):return int(name[1:]),None,('pristine' if name=='B0' else 'observe' if detail else 'historical')
        return 8,folder/(name+'.model'),'meta/'+('observe' if detail else 'normal')
    for name in names:
        mode,model,exe=args(name,True)
        df=pd.read_csv(io.StringIO(native(ids('strategy-details',z),mode,'detail',model,exe)),float_precision='round_trip');df['method']=name;detail.append(df)
    d=pd.concat(detail);d.to_csv(R/('strategy-'+phase+'-detail.csv.gz'),index=False)
    quality=pd.DataFrame([dict(method=k,**safety(v)) for k,v in d.groupby('method')]).set_index('method');quality.to_csv(R/('strategy-'+phase+'-safety.csv'))
    for rep in range(8):
        for scene,g in z.groupby('scene'):
            for subset,frame in ([('full',g)] if phase=='valid' else [('full',g),('hard',g[g.hard])]):
                path=ids('strategy-panel',frame.iloc[rng.permutation(len(frame))]);jobs=names.copy();rng.shuffle(jobs)
                for name in jobs:
                    mode,model,exe=args(name,False);loops=8 if g.source.iloc[0]=='older' else 1
                    ns,h,c,_=native(path,mode,'batch',model,exe,loops).strip().split(',')
                    ref=d[d.method==name].set_index('row').loc[frame.row]
                    assert int(h)==ref.hit.sum()*loops and np.isclose(float(c),ref.loc[ref.hit==1,'toi'].sum()*loops,rtol=1e-12,atol=1e-10)
                    rows.append([rep,scene,g.source.iloc[0],subset,name,len(frame),loops,int(ns),int(h),float(c)])
        t=pd.DataFrame(rows,columns='round scene source subset method n loops ns hits checksum'.split());t.to_csv(R/('strategy-'+phase+'-times.csv'),index=False)
    if phase=='valid':
        t['time']=t.ns/t.loops
        v=t[t['round']>0].pivot(index=['scene','round'],columns='method',values='time')
        scores=v.div(v.B0,axis=0).groupby('scene').median().mean().sort_values();scores.to_csv(R/'strategy-validation-ranking.csv')
        winner=next(n for n in scores.index if n.startswith('strategy') and quality.loc[n,['missed','late','indeterminate','caps','overflows']].sum()==0 and quality.loc[n,'certified_hits']<=quality.loc['B0','certified_hits'])
        (folder/'selection.json').write_text(json.dumps({'selected':winner})+'\n')
