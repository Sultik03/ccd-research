"""Shared immutable model/config resolver for observation and optional reviewer batch timing."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

PUB=Path(__file__).resolve().parents[1]
REPO=PUB.parent

def require(condition,message):
    if not condition: raise ValueError(message)

def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def selection():
    config=json.loads((PUB/'config/selection.json').read_text())
    records={r['id']:r for r in config['candidates']}
    for r in records.values():
        require(digest(PUB/r['path'])==r['sha256'],f"wrong model bytes for {r['id']}")
    return records,records[config['selected']]

def run(binary,inputs,ids,action,record=None,mode=6,loops=1):
    env=dict(os.environ,FIN_WARM='0')
    model='-'
    if record:
        model=PUB/record['path']
        require(digest(model)==record['sha256'],'model checksum changed')
        env.update(CCD_LAYOUT=record['layout'],CCD_FEATURES=record['features'],FIN_WARM=str(record['warm']))
        mode=record['mode']
    return subprocess.check_output([str(binary),str(inputs),str(ids),str(mode),action,str(model),str(loops)],env=env)

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('binary');p.add_argument('inputs');p.add_argument('ids');p.add_argument('action',choices=['detail','batch']);p.add_argument('--loops',type=int,default=1)
    a=p.parse_args();_,model=selection()
    sys.stdout.buffer.write(run(a.binary,a.inputs,a.ids,a.action,model,loops=a.loops))
