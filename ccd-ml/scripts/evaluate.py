"""Use validation to select variants; run frozen selections on all held-out scenes."""
from common import *
import gzip,json,sys
phase=sys.argv[1];rng=np.random.default_rng(142067 if phase=='valid' else 142068)
def model_path(name):return (M/(name+'.model')) if (M/(name+'.model')).exists() else None
base_modes={'B0':0,'B3':3,'B4':4,'B5':5,'B6':6,'dispatch':12,'edge':7}
if phase=='valid':
    methods=['B0','B3','B5','B6']+[p.stem for p in sorted(M.glob('*.model'))]
else:
    config=json.loads((M/'selection.json').read_text())
    methods=list(dict.fromkeys([*base_modes,config['linear'],config['tree'],'imitation','tree-10','tree-aggregate']))
z=q[q.part==phase]
all_details=[]
for name in methods:
    mode=base_modes.get(name,8)
    a=details(z,'details-'+phase,mode,model_path(name));a['method']=name;all_details.append(a)
df=pd.concat(all_details,ignore_index=True)
df.to_csv(R/(phase+'-detail.csv.gz'),index=False)
quality=pd.DataFrame([dict(method=k,**safety(v)) for k,v in df.groupby('method')])
quality.to_csv(R/(phase+'-safety.csv'),index=False)
times=[]
for rep in range(8):
    for scene,g in z.groupby('scene'):
        sets=[('full',g)] if phase=='valid' else [('full',g),('hard',g[g.hard])]
        for subset,frame in sets:
            f=ids('panel',frame.iloc[rng.permutation(len(frame))]);jobs=methods.copy()
            if phase=='test':jobs+=['B0-repeat']
            rng.shuffle(jobs)
            for name in jobs:
                mode=base_modes.get(name,0 if name=='B0-repeat' else 8)
                loops= 8 if g.source.iloc[0]=='older' else 1
                ns,h,checksum,bytes_=native(f,mode,'batch',model_path(name),loops=loops).strip().split(',')
                ref=df[df.method==('B0' if name=='B0-repeat' else name)].set_index('row').loc[frame.row]
                assert int(h)==int(ref.hit.sum())*loops
                expected=ref.loc[ref.hit==1,'toi'].sum()*loops
                assert np.isclose(float(checksum),expected,rtol=1e-12,atol=1e-10)
                times.append([rep,scene,g.source.iloc[0],subset,name,len(frame),loops,int(ns),int(h),float(checksum)])
    pd.DataFrame(times,columns='round scene source subset method n loops ns hits checksum'.split()).to_csv(R/(phase+'-times.csv'),index=False)
t=pd.DataFrame(times,columns='round scene source subset method n loops ns hits checksum'.split());t['ns_call']=t.ns/t.loops
if phase=='valid':
    a=t[t['round']>0].pivot(index=['round','scene'],columns='method',values='ns_call')
    score=a.div(a.B0,axis=0).groupby('scene').median().mean().sort_values()
    good=quality.set_index('method')
    eligible=[k for k in score.index if not good.loc[k,['missed','late','indeterminate','caps','overflows']].sum() and good.loc[k,'certified_hits']<=good.loc['B0','certified_hits']]
    winners={}
    for key in ['linear','tree']:
        winners[key]=next((m for m in eligible if m.startswith(key)),None)
        if not winners[key]: raise ValueError('no admissible '+key)
    winners['trained']=min(winners.values(),key=lambda k:score[k]);winners['fixed']=next(k for k in eligible if k in ['B0','B3','B5','B6'])
    (M/'selection.json').write_text(json.dumps(winners,indent=2)+'\n')
    score.to_csv(R/'validation-ranking.csv',header=['balanced_ratio'])
    print(winners,flush=True)
