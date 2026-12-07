"""Offline release check. Optional raw-input mode verifies deterministic native results, never clock times anew."""
import argparse
import gzip
import os
from pathlib import Path
import shutil
import subprocess
import sys
import pandas as pd
from frozen import PUB,REPO,require
from verify import main as verify

def same_csv(a,b):
    pd.testing.assert_frame_equal(pd.read_csv(a,float_precision='round_trip'),pd.read_csv(b,float_precision='round_trip'),check_exact=True)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('out',type=Path);p.add_argument('--build',type=Path);p.add_argument('--data',type=Path);p.add_argument('--trace-ids',action='store_true');a=p.parse_args()
    out=a.out.resolve()
    require(not out.exists() and not out.is_relative_to(REPO),'new external output directory required')
    require(bool(a.build)==bool(a.data) and (not a.trace_ids or a.data),'supply build and data together')
    verify();out.mkdir(parents=True)
    env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',MPLCONFIGDIR=str(out/'matplotlib'),SOURCE_DATE_EPOCH='0')
    def run(name,*args):subprocess.run([sys.executable,PUB/'scripts'/name,*map(str,args)],check=True,env=env)
    audit=PUB/'evidence/audit'
    reports=out/'recomputed';reports.mkdir()
    for f in ['matched-tape-times.csv','replication-times.csv']:shutil.copyfile(audit/f,reports/f)
    run('control_summary.py',reports);same_csv(reports/'matched-control.csv',audit/'matched-control.csv')
    run('paper_assets.py',out/'assets')
    for f in (PUB/'paper/assets').glob('*'):
        if f.suffix in {'.csv','.tex'}:require(f.read_bytes()==(out/'assets'/f.name).read_bytes(),'paper table differs '+f.name)
    if a.data:
        run('native_check.py',a.build,a.data,out/'native')
        same_csv(out/'native/finalist-safety.csv',audit/'finalist-safety.csv')
        run('audit_tables.py',PUB/'evidence/archive',a.data/'cohort.csv.gz',reports)
        for f in reports.glob('*.csv'):same_csv(f,audit/f.name)
        if a.trace_ids:
            run('agreement.py',a.build/'final',a.data,out/'agreement')
            for name in ['native-test-agreement.csv.gz','native-validation-agreement.csv','validation-on-policy.csv']:
                same_csv(out/'agreement'/name,audit/name)
            ids=out/'trace-ids.csv';run('trace_manifest.py',a.build/'final/normal',a.data,ids)
            require(ids.read_bytes()==gzip.decompress((audit/'trace-samples.csv.gz').read_bytes()),'candidate-state manifest differs')
    print('PASS: frozen evidence and article tables. Regenerated assets:',out/'assets')
if __name__=='__main__':main()
