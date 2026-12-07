"""Run from the experiment workspace. Build the validator using build.sh or README."""
import bisect, collections, csv, ctypes, hashlib, io, json, random, re, struct, subprocess, tarfile
from contextlib import contextmanager
from fractions import Fraction
from pathlib import Path
from fetch_archives import ARCHIVES

K=Path(__file__).resolve().parent
R=K/'results'
R.mkdir(exist_ok=True)
D=Path('derived'); D.mkdir(exist_ok=True)
lib=ctypes.CDLL(str(Path('validate.so').resolve()))
lib.validate.argtypes=[ctypes.c_char_p,ctypes.c_size_t]; lib.validate.restype=ctypes.c_long
digest=lambda b: hashlib.sha256(b).hexdigest()
def filehash(p):
    with open(p,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

@contextmanager
def stream(p):
    with subprocess.Popen(['gzip','-dc',str(p)],stdout=subprocess.PIPE) as proc:
        with tarfile.open(fileobj=proc.stdout,mode='r|',bufsize=1024*1024) as tar:
            yield tar
        # Read through the gzip trailer, including tar end padding.
        proc.stdout.read()
        if proc.wait(): raise RuntimeError(f'gzip failed: {p}')

def write_table(name, rows):
    with (R/name).open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def exact_rows(lines):
    ans=[]
    for line in lines:
        row=list(map(int,line.split(b',')))
        ans += [Fraction(row[i],row[i+1]) for i in (0,2,4)]
    assert len(ans)==24
    return ans

records=[]; frames=[]; archives=[]; root_manifest=[]; rationals={}
def save(scene,frame,j,label,group,lines):
    q=exact_rows(lines); coords=list(map(float,q))
    xy=struct.pack('<24d',*coords)
    key=f'{scene}/{frame}/{j}'
    records.append(dict(id=key,scene=scene,frame=frame,index=j,group=group,label=int(label),
                         rounded=sum(Fraction.from_float(x)!=y for x,y in zip(coords,q)),
                         geometry_sha256=digest(xy), coords=xy))
    if group=='contact' or (group=='main' and label) or (group=='main' and sum(k.startswith(scene+'/') for k in rationals)<12):
        rationals[key]=[str(x) for x in q]

for s,scene in enumerate(sorted(ARCHIVES)):
    archive=Path('archives')/(scene+'.tar.gz')
    labels={}; fq={}; fr={}; roots={}; sums={}; sha={}
    with stream(archive) as tar:
        for m in tar:
            if not m.isfile(): continue
            path=Path(m.name)
            match=re.fullmatch(r'(\d+)vf_mma_bool.json',path.name)
            if match and path.parent.name=='mma_bool':
                idx=int(match[1]); assert idx not in labels
                data=tar.extractfile(m).read()
                a=json.loads(data); assert isinstance(a,list) and all(type(v)==bool for v in a)
                labels[idx]=a; sums[idx]=digest(data)
            match=re.fullmatch(r'(\d+)vf.csv',path.name)
            if match and path.parent.name=='queries':
                idx=int(match[1]); assert idx not in fq;fq[idx]=m.name
            match=re.fullmatch(r'(\d+)vf_roots.tar(?:.gz)?',path.name)
            if match and path.parent.name=='roots':
                idx=int(match[1]);assert idx not in fr;fr[idx]=m.name
    assert labels.keys()==fq.keys(), (scene,labels.keys()^fq.keys())
    order=sorted(labels); n=sum(map(len,labels.values()))
    rng=random.Random(20261203+s)
    chosen=set(rng.sample(range(n),min(2048,n)))
    pos=[]; offset=0
    for frame in order:
        pos.extend((frame,j) for j,b in enumerate(labels[frame]) if b);offset+=len(labels[frame])
    extra=set(rng.sample(pos,min(16,len(pos))))
    wanted={}; offset=0
    for frame in order:
        wanted[frame]={j:('main' if offset+j in chosen else 'contact') for j in range(len(labels[frame])) if offset+j in chosen or (frame,j) in extra}
        offset+=len(labels[frame])
    qnames={v:k for k,v in fq.items()}; rnames={v:k for k,v in fr.items()}
    with stream(archive) as tar:
        for m in tar:
            if m.name in qnames:
                frame=qnames[m.name]; data=tar.extractfile(m).read()
                nr=lib.validate(data,len(data))
                assert nr==8*len(labels[frame]), (scene,frame,nr,len(labels[frame]),data[:100],data[-100:])
                sha[frame]=digest(data)
                if wanted[frame]:
                    lines=data.splitlines()
                    for j,g in wanted[frame].items():
                        save(scene,frame,j,labels[frame][j],g,lines[j*8:j*8+8])
            if m.name in rnames:
                frame=rnames[m.name]
                data=tar.extractfile(m).read()
                ids=[]
                if data:
                    with tarfile.open(fileobj=io.BytesIO(data),mode='r:*') as inner:
                        for item in inner:
                            mm=re.fullmatch(r'(\d+)vf_q(\d+)_roots.wxf',Path(item.name).name)
                            if not mm or not item.isfile(): continue
                            assert int(mm[1])==frame
                            j=int(mm[2]);ids.append(j)
                            if j in wanted[frame]:
                                dest=D/'roots'/scene;dest.mkdir(exist_ok=True,parents=True)
                                (dest/Path(item.name).name).write_bytes(inner.extractfile(item).read())
                roots[frame]=set(ids);assert len(ids)==len(set(ids))
                root_manifest.append(dict(scene=scene,frame=frame,sha256=digest(data),wxf=len(ids)))
    rootdiff=0
    for frame in order:
        actual=roots.get(frame,set()); expected={j for j,b in enumerate(labels[frame]) if b}
        rootdiff+=len(actual^expected)
        frames.append(dict(scene=scene,frame=frame,n=len(labels[frame]),positives=sum(labels[frame]),
                           query_file=fq[frame],query_sha256=sha[frame],labels_sha256=sums[frame],
                           wxf=len(actual),wxf_id_difference=len(actual^expected)))
    archives.append(dict(scene=scene,sha256=filehash(archive),bytes=archive.stat().st_size,
                         frames=len(order),queries=n,true=len(pos),root_archives=len(fr),root_id_difference=rootdiff))
    print(archives[-1],flush=True)

# The older collection embeds its label in all eight rows.
rng=random.Random(20261203); legacy=[]
for p in sorted(Path('Sample-Queries').glob('*/vertex-face/*.csv')):
    data=p.read_bytes(); lines=data.splitlines(); assert len(lines)%8==0
    n=len(lines)//8; labels=[]
    for i in range(n):
        rows=[line.rsplit(b',',1) for line in lines[8*i:8*i+8]]
        assert all(len(row)==2 for row in rows)
        y={int(row[1]) for row in rows}; assert len(y)==1 and y<={0,1}
        labels.append(y.pop())
    cols=b'\n'.join(line.rsplit(b',',1)[0] for line in lines)
    assert lib.validate(cols,len(cols))==8*n
    scene=p.parent.parent.name
    if scene.startswith('erleben-') or scene=='unit-tests':
        for i in sorted(rng.sample(range(n),min(8,n))):
            save(scene,p.stem,i,labels[i],'stress',lines[8*i:8*i+8])
    legacy.append(dict(file=p.as_posix(),queries=n,positives=sum(labels),sha256=digest(data)))
records.sort(key=lambda r:(r['scene'],str(r['frame']),r['index']))
with (D/'coords.bin').open('wb') as f:
    for r in records:f.write(r.pop('coords'))
(D/'exact.json').write_text(json.dumps(rationals))
write_table('queries.csv',records); write_table('frames.csv',frames);write_table('archives.csv',archives)
write_table('root_archives.csv',root_manifest); write_table('legacy.csv',legacy)
