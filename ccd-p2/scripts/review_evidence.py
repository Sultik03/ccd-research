"""Recompute attached aggregates and compare the common Phase 1 files without repeating their simulations."""
from pathlib import Path
import gzip,glob,hashlib,json,re,subprocess,csv,os
import numpy as np,pandas as pd
p=Path(__file__).resolve().parents[1];a=p/'incoming/claude_review/results'
reference=p/'reference/phase1'
matches={}
for f in ['cex.txt','fixture_scale.txt','vf_error_poly.txt','midpoint_check.txt','errsim_seed1_N20000.txt','fma_check.txt']:
    g=reference/('fma_check_clean_build.txt' if f=='fma_check.txt' else f)
    matches[f]=(a/'archive_repro'/f).read_bytes()==g.read_bytes()
assert all(matches.values())
f=pd.read_csv(a/'filter_runs/fixture_scaledtol.csv')
rates={}
for name,z in f.groupby('filter'):
    rates[name]=dict(n=len(z),miss=int(z.miss.sum()),zero=int(z.toi_zero.sum()),late=int(z.late.sum()))
ks=set(f.query("filter=='auto' and hit==1").id.str[2:].astype(int))
assert ks==set(range(7,18))
old=pd.read_csv(a/'filter_runs/sample_vf.csv.gz')
og={}
for name,z in old.groupby('filter'):
    pos=np.isfinite(z.tstar)
    assert set(z.loc[pos,'tstar'])=={1}
    og[name]={'n':len(z),'pos':int(pos.sum()),'fn':int((pos&(z.hit==0)).sum()),'neg_hits':int(((~pos)&(z.hit==1)).sum())}
rb=[]
for n in sorted((a/'filter_runs').glob('rand*.csv')):
    z=pd.read_csv(n);y=z[z['filter']=='paper']
    rb.append({'file':n.stem,'n':len(y),'miss_all_arms':int(z.miss.sum()),'late_all_arms':int(z.late.sum()),'paper_zero':int(y.toi_zero.sum())})
def fma(obj):
    objdump=subprocess.check_output(['objdump','-d',str(obj)],text=True)
    return len(re.findall(r'\bvfn?m(?:add|sub)\w*\b',objdump))
root=Path(os.environ.get('PHASE1_BUILD',p.parent/'ccd-final/scratch/native'))
counts={'phase1_default':fma(next(root.rglob('avx.cpp.o'))),'strict':fma(p/'build/avx.o')}
digest=hashlib.sha256((p/'reference/claude_review_findings.zip').read_bytes()).hexdigest()
(p/'results/claude-crosscheck.json').write_text(json.dumps(dict(zip_sha256=digest,common_files=matches,supplied_scaled=rates,supplied_older=og,supplied_synthetics=rb,corner_fma_counts=counts),indent=2)+'\n')
