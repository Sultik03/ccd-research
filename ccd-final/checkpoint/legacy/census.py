"""Full-archive census. Structural checks in audit.py are independent of this pass."""
import csv,gzip,json,re,subprocess,tarfile
from pathlib import Path
from fetch_archives import ARCHIVES
K=Path(__file__).resolve().parent;R=K/'results'
with gzip.open(R/'census.csv.gz','wt',compresslevel=3) as out:
    out.write('scene,frame,index,label,hit,toi,tol,nodes,splits,depth,queue,cap,overflow\n')
    for scene in sorted(ARCHIVES):
        archive=Path('archives')/(scene+'.tar.gz')
        labels={}; answers={}
        with subprocess.Popen(['gzip','-dc',str(archive)],stdout=subprocess.PIPE) as proc:
            with tarfile.open(fileobj=proc.stdout,mode='r|',bufsize=1024*1024) as tar:
                for m in tar:
                    name=Path(m.name)
                    if not m.isfile():continue
                    lab=re.fullmatch(r'(\d+)vf_mma_bool.json',name.name)
                    vf=re.fullmatch(r'(\d+)vf.csv',name.name)
                    if lab and name.parent.name=='mma_bool':
                        labels[int(lab[1])]=json.loads(tar.extractfile(m).read())
                    if vf and name.parent.name=='queries':
                        ans=subprocess.run(['./census'],input=tar.extractfile(m).read(),capture_output=True,check=True)
                        answers[int(vf[1])]=ans.stdout
            proc.stdout.read()
            assert proc.wait()==0
        assert answers.keys()==labels.keys()
        for frame in sorted(labels):
            a=answers[frame].decode().splitlines(); assert len(a)==len(labels[frame])
            for j,(truth,result) in enumerate(zip(labels[frame],a)):
                out.write(f'{scene},{frame},{j},{int(truth)},{result}\n')
        out.flush();print(scene,sum(map(len,labels.values())),flush=True)
