"""Reconstruct the frozen cohort in an external directory from verified upstream sources."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tarfile
import tempfile
import urllib.parse
import urllib.request
import importlib.util
from fractions import Fraction

import numpy as np
import pandas as pd
from wolframclient.deserializers import binary_deserialize

PUB = Path(__file__).resolve().parents[1]
BASE = PUB.parent
SAMPLE = 'a744562c7a842e9eee033fcea290e75a4a8e7b4e'
spec = importlib.util.spec_from_file_location('ccd_exact_wxf', BASE/'kit/roots.py')
decoder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(decoder)

def require(condition, message):
    if not condition:
        raise ValueError(message)

def unpack_coordinates(lines):
    values = []
    for line in lines:
        x = list(map(int, line.split(',')[:6]))
        values.extend(Fraction(x[i], x[i+1]) for i in (0, 2, 4))
    require(len(values)==24, 'invalid primitive')
    return values

def initial_contact(values):
    def sub(a,b): return tuple(x-y for x,y in zip(a,b))
    def dot(a,b): return sum(x*y for x,y in zip(a,b))
    def cross(a,b): return tuple(a[(k+1)%3]*b[(k+2)%3]-a[(k+2)%3]*b[(k+1)%3] for k in range(3))
    p,a,b,c=[values[i:i+3] for i in (0,3,6,9)]
    u,v,w=sub(b,a),sub(c,a),sub(p,a)
    n=cross(u,v)
    if any(n):
        U,V=dot(cross(w,v),n),dot(cross(u,w),n)
        return dot(w,n)==0 and min(U,V)>=0 and U+V<=dot(n,n)
    return any(not any(cross(sub(p,i),sub(j,i))) and dot(sub(p,i),sub(p,j))<=0 for i,j in [(a,b),(b,c),(c,a)])

def earliest(wxf):
    bounds=[]
    for sol in binary_deserialize(wxf):
        t,=[e[1] for e in sol if str(e.head)=='Rule' and e[0]=='t']
        bounds.append(decoder.enclosure(t))
    lo,hi=min(x[0] for x in bounds),min(x[1] for x in bounds)
    require(0<=lo<=hi<=1,'invalid TOI interval')
    return str(lo),str(hi)

def read_scene(path, frames):
    geometry, labels, roots = {}, {}, {}
    with tarfile.open(path,mode='r|gz') as tar:
        for m in tar:
            p=Path(m.name)
            if not m.isfile(): continue
            match=re.fullmatch(r'(\d+)vf(?:\.csv|_mma_bool\.json|_roots\.tar(?:\.gz)?)',p.name)
            if not match or int(match[1]) not in frames: continue
            frame=int(match[1]); ids=frames[frame]
            if p.parent.name=='queries' and p.suffix=='.csv':
                lines=tar.extractfile(m).read().decode().splitlines()
                for j in ids: geometry[frame,j]=unpack_coordinates(lines[8*j:8*j+8])
            elif p.parent.name=='mma_bool' and p.suffix=='.json':
                truth=json.load(tar.extractfile(m))
                for j in ids: labels[frame,j]=int(truth[j])
            elif p.parent.name=='roots' and '_roots.tar' in p.name:
                body=tar.extractfile(m).read()
                if not body: continue
                with tarfile.open(fileobj=io.BytesIO(body)) as inner:
                    for entry in inner:
                        q=re.fullmatch(r'(\d+)vf_q(\d+)_roots.wxf',Path(entry.name).name)
                        if q and int(q[1])==frame and int(q[2]) in ids:
                            roots[frame,int(q[2])]=inner.extractfile(entry).read()
    return geometry, labels, roots

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('out',type=Path)
    ap.add_argument('--archives',type=Path,help='directory with all six pinned tar.gz files')
    ap.add_argument('--sample-git',help='local pinned older sample checkout')
    args=ap.parse_args(); out=args.out.resolve()
    require(not out.is_relative_to(BASE) and not out.exists(),'use a new external output directory')
    out.parent.mkdir(parents=True,exist_ok=True)
    split=pd.read_csv(BASE/'ccd-ml/data/splits.csv.gz',keep_default_na=False)
    coords=np.full((split.row.max()+1,28),np.nan,dtype='<f8')
    refs={}; truth={}; fixed=set((PUB/'config/initial-contact-ids.txt').read_text().splitlines()); used=set()
    domain=pd.read_csv(BASE/'ccd-p2/results/nyu-domain.csv').set_index('scene')
    def record(row,g,label):
        arr=np.array(g,dtype='<f8')
        require(hashlib.sha256(arr.tobytes()).hexdigest()==row.sha256, f'geometry mismatch {row.id}')
        coords[row.row,:24]=arr;coords[row.row,24]=1e-6
        coords[row.row,25:]=domain.loc[row.scene,['max_x','max_y','max_z']] if row.source=='nyu' else np.abs(arr.reshape(8,3)).max(axis=0)
        truth[row.id]=label
    pins=pd.read_csv(BASE/'kit/provenance/pinned_archives.csv').set_index('scene')
    urls={'armadillo-rollers':3,'cloth-ball':4,'cloth-funnel':5,'n-body-simulation':6,'rod-twist':7,'puffer-ball':8}
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        temp=Path(tmp); target=temp/'ready';target.mkdir()
        for scene,rows in split[split.source=='nyu'].groupby('scene'):
            if args.archives: tarpath=args.archives/(scene+'.tar.gz')
            else:
                stem=scene+('-boxes+queries+mma_bool+roots' if scene in ('rod-twist','puffer-ball') else '')
                url=f'https://archive.nyu.edu/bitstream/2451/74508/{urls[scene]}/{urllib.parse.quote(stem)}.tar.gz'
                tarpath=temp/'source.tar.gz'
                subprocess.run(['curl','-fLsS','--retry','3',url,'-o',str(tarpath)],check=True)
            with tarpath.open('rb') as src:
                require(tarpath.stat().st_size==pins.at[scene,'bytes'] and hashlib.file_digest(src,'sha256').hexdigest()==pins.at[scene,'sha256'],f'archive digest mismatch {scene}')
            frames={}
            for key in rows.id:
                _,f,j=key.split('/');frames.setdefault(int(f),set()).add(int(j))
            geom,labels,roots=read_scene(tarpath,frames)
            for row in rows.itertuples():
                _,f,j=row.id.split('/'); key=int(f),int(j); g=geom[key];label=labels[key];record(row,g,label)
                require(bool(label)==(key in roots),f'root coverage mismatch {row.id}')
                if row.id in fixed:
                    require(label==1 and initial_contact(g),f'failed exact fallback {row.id}')
                    refs[row.id]=('0','0');used.add(row.id)
                elif label: refs[row.id]=earliest(roots[key])
            print('source, geometries and roots verified',scene,len(rows),flush=True)
            if not args.archives:tarpath.unlink()
        require(used==fixed and len(used)==23,'incorrect fallback coverage')
        # git show reads committed bytes even if the supplied clone has local working-tree changes.
        sample=Path(args.sample_git).resolve() if args.sample_git else temp/'sample'
        if not args.sample_git:
            subprocess.run(['git','init','-q',sample],check=True)
            subprocess.run(['git','-C',sample,'fetch','-q','--depth=1','https://github.com/Continuous-Collision-Detection/Sample-Queries',SAMPLE],check=True)
        older=split[split.source=='older']
        for (scene,file),group in older.groupby(['scene','frame_or_file']):
            lines=subprocess.check_output(['git','-C',sample,'show',f'{SAMPLE}:{scene}/vertex-face/{file}.csv'],text=True).splitlines()
            for row in group.itertuples():
                j=int(row.id.rsplit('/',1)[1]);v=lines[8*j:8*j+8];lab={int(l.rsplit(',',1)[1]) for l in v}
                require(len(lab)==1, f'label mismatch {row.id}');record(row,unpack_coordinates(v),lab.pop())
        sep=pd.read_csv(BASE/'ccd-p2/results/separation.csv').set_index('row').certified_above_distance_tol
        split['label']=split.id.map(truth);split['lo']=[refs.get(k,('',''))[0] for k in split.id];split['hi']=[refs.get(k,('',''))[1] for k in split.id]
        split['certified_above_tol']=split.row.map(sep).fillna(0).astype(int)
        totals=split.assign(exact=split.lo.ne('')).groupby('part').agg(n=('row','size'),positive=('label','sum'),exact=('exact','sum'))
        require(totals.loc[['train','valid','test']].values.tolist()==[[10240,6126,6126],[2849,524,524],[6144,3469,3453]],'wrong reference counts')
        coords.tofile(target/'input.bin');split.to_csv(target/'cohort.csv.gz',index=False)
        target.rename(out)
if __name__=='__main__': main()
