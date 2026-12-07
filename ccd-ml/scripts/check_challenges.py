from common import *
import json
meta=pd.read_csv(prev/'data/metadata.csv',keep_default_na=False).set_index('row',drop=False)
g=meta[meta.group.isin(['contact','stress','fixture'])].copy();g['tests']=1
base=pd.read_csv(R/'challenge-detail.csv',float_precision='round_trip')
frames=[base.assign(experiment='early')];z=base[base.method=='B0'].set_index('row')
for kind,selector in [('deep','deep'),('strategy','meta')]:
    folder=M/kind;names=json.loads((folder/'selection.json').read_text()).values()
    for name in names:
        a=pd.read_csv(io.StringIO(native(ids('challenges-end',g),8,'detail',folder/(name+'.model'),selector+'/observe')),float_precision='round_trip')
        a['method']=name;a['experiment']=kind;frames.append(a)
ch=pd.concat(frames,ignore_index=True)
ch.to_csv(R/'all-challenge-detail.csv',index=False)
out=[]
for (kind,name),v in ch.groupby(['experiment','method']):
    v=v.set_index('row');assert v.index.equals(z.index) and (v.hit.lt(0)==z.hit.lt(0)).all()
    for group,part in [('all',v),*v.groupby(g.group)]:
        ref=g.loc[part.index];ok=part.hit>=0
        ix=ref[ok & ref.lo.ne('') & part.hit.eq(1)].index
        late=sum(Fraction(float(part.loc[i,'toi']))>Fraction(ref.loc[i,'hi']) for i in ix)
        indet=sum(Fraction(ref.loc[i,'lo'])<Fraction(float(part.loc[i,'toi']))<=Fraction(ref.loc[i,'hi']) for i in ix)
        out.append([kind,name,group,len(part),int((~ok).sum()),int((ok & (ref.label==1)&(part.hit==0)).sum()),len(ix),late,indet,int(part.cap.sum()),int(part.overflow.sum())])
pd.DataFrame(out,columns='experiment method group n rejected missed exact late indeterminate caps overflows'.split()).to_csv(R/'challenge-summary.csv',index=False)
