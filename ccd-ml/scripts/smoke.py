"""Check relocated native builds using the archived fitted models and deterministic outputs."""
from common import *
import json
selection=json.loads((M/'selection.json').read_text())
pan=q[q.part=='test'].groupby('scene').head(16)
for experiment,folder,prefix,exe,names in [
    ('early',M,'','observe',[selection['linear'],selection['tree']]),
    ('deep',M/'deep','deep-','deep/observe',list(json.loads((M/'deep/selection.json').read_text()).values())),
    ('strategy',M/'strategy','strategy-','meta/observe',list(json.loads((M/'strategy/selection.json').read_text()).values()))]:
    ref=pd.read_csv(R/(prefix+'test-detail.csv.gz'),float_precision='round_trip')
    for n in names:
        raw=native(ids('smoke',pan),8,'detail',folder/(n+'.model'),exe)
        live=pd.read_csv(io.StringIO(raw),float_precision='round_trip').set_index('row')
        old=ref[ref.method==n].set_index('row').loc[live.index]
        assert live.equals(old[live.columns]),(experiment,n)
print('Five exported policies matched every archived numeric and counter field on 48 held-out queries each.')
