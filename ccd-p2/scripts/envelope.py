"""Read every VF geometry once for coordinate and parameter bounds. Existing labels and solver outcomes are untouched."""
import argparse, gzip, hashlib, io, re, subprocess, tarfile
import numpy as np,pandas as pd
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('archives',type=Path);p.add_argument('exe',type=Path);p.add_argument('out',type=Path)
a=p.parse_args(); summary=[]
for scene in ['armadillo-rollers','cloth-ball','cloth-funnel','n-body-simulation','puffer-ball','rod-twist']:
    frames=[]
    with subprocess.Popen(['gzip','-dc',str(a.archives/(scene+'.tar.gz'))],stdout=subprocess.PIPE) as proc:
        with tarfile.open(fileobj=proc.stdout,mode='r|',bufsize=1<<20) as tf:
            for obj in tf:
                if not re.search(r'/queries/\d+vf\.csv$',obj.name): continue
                raw=subprocess.run([str(a.exe.resolve())],input=tf.extractfile(obj).read(),check=True,stdout=subprocess.PIPE).stdout
                if raw:frames.append(np.loadtxt(io.BytesIO(raw),delimiter=',',ndmin=2))
        proc.stdout.read()
        assert proc.wait()==0
    dat=np.vstack(frames);m=dat[:,:3].max(axis=1);t=dat[:,3]
    summary.append(dict(scene=scene,n=len(m),max_x=dat[:,0].max(),max_y=dat[:,1].max(),max_z=dat[:,2].max(),M_min=m.min(),M_p50=np.median(m),M_p95=np.quantile(m,.95),M_max=m.max(),min_parameter_tol=t.min(),guard_rejected=int((dat[:,4]==0).sum())))
    pd.DataFrame(summary).to_csv(a.out,index=False)
    print(scene,len(m),flush=True)
