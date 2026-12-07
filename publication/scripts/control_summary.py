"""Summarize paired, equal-replay comparisons, validating timed hits, checksums and split lengths."""
from pathlib import Path
import sys,pandas as pd, numpy as np
P=Path(sys.argv[1]);t=pd.read_csv(P/'matched-tape-times.csv');t=t[t['round']>0].copy();t[['sc','sub']]=t.scene.str.split('|',expand=True);t['time']=t.ns/t.loops
rows=[]
for sub,g in t.groupby('sub'):
    for sc,z in [('pooled',g),*g.groupby('sc')]:
        a=z.groupby(['round','method']).time.sum().unstack()
        def sums(k):
            return z.groupby(['round','method'])[k].sum().unstack()
        assert np.allclose(sums('checksum')['selected'],sums('checksum')['tape-learned'],rtol=0,atol=1e-9)
        assert (sums('hits')['selected']==sums('hits')['tape-learned']).all()
        assert (sums('hits')['B6']==sums('hits')['tape-default']).all()
        assert np.allclose(sums('checksum')['B6'],sums('checksum')['tape-default'],rtol=0,atol=1e-9)
        S=sums('tape_bytes')['tape-learned'];assert S.nunique()==1
        for name,y in {'learner/default':a.selected/a.B6,'learner tape/default':a['tape-learned']/a.B6,'teacher tape/default':a['tape-teacher']/a.B6,'default tape/default':a['tape-default']/a.B6,'learner tape/teacher tape':a['tape-learned']/a['tape-teacher'],'learner tape/default tape':a['tape-learned']/a['tape-default'],'learner live minus own tape ns':(a.selected-a['tape-learned'])/S,'own tape budget ns':(a.B6-a['tape-learned'])/S,'trajectory difference ns':(a['tape-learned']-a['tape-teacher'])/S,'net learner minus default ns':(a.selected-a.B6)/S}.items():
            rows.append(dict(subset=sub,scene=sc,metric=name,q25=y.quantile(.25),median=y.median(),q75=y.quantile(.75),min=y.min(),max=y.max(),rounds=len(y),learned_splits=S.iloc[0]))
df=pd.DataFrame(rows);df.to_csv(P/'matched-control.csv',index=False)
print(df[df.scene=='pooled'].round(3).to_string(index=False))
