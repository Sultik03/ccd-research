"""Construct the complete selected input panel without depending on solver outcomes."""
import csv,gzip,hashlib,json,os,random,struct,tarfile,re
from fractions import Fraction
from pathlib import Path
import numpy as np
R=Path('results');I=Path('inputs');P=Path('provenance')
for d in (R,I,P,I/'roots'):d.mkdir(exist_ok=True)
DATA=Path(os.environ.get('CCD_DATA','external'))
old=DATA/'Sample-Queries';new=DATA/'Sample-Scalable-CCD-Data'
records=[];sources=[]; roots=[];rng=random.Random(704911)
def sha(b):return hashlib.sha256(b).hexdigest()
def mark(path,data):sources.append((str(path.relative_to(DATA)),sha(data),len(data)))
def save(collection,scene,typ,name,j,label,lines):
    idx=len(records); q=[]; fields=[]
    for l in lines:
        row=list(map(int,l.split(b',')));fields.append(row)
        assert len(row)==(6 if collection=='scalable' else 7)
        if len(row)==7:assert row[-1]==label
        q.extend(Fraction(row[k],row[k+1]) for k in (0,2,4))
    f=list(map(float,q));raw=struct.pack('<24d',*f)
    binary.write(raw);meta.write(bytes([typ=='vf']))
    exact.write(json.dumps(fields,separators=(',',':'))+'\n')
    records.append((idx,collection,scene,typ,name,j,int(label),sum(Fraction(x)!=y for x,y in zip(f,q)),sha(raw)))
    return idx
with (I/'xyz.bin').open('wb') as binary,(I/'vf.bin').open('wb') as meta,gzip.open(I/'source_rows.jsonl.gz','wt') as exact:
    for scene in sorted(d.name for d in old.iterdir() if (d/'edge-edge').is_dir()):
        group='simulation' if scene in ('chain','golf-ball','cow-heads','mat-twist') else 'constructed'
        for typ,folder in [('ee','edge-edge'),('vf','vertex-face')]:
            blocks=[]
            for p in sorted((old/scene/folder).glob('*.csv')):
                data=p.read_bytes();mark(p,data);lines=data.splitlines();assert len(lines)%8==0
                blocks.extend((p.name,j,lines[j*8:j*8+8]) for j in range(len(lines)//8))
            count=min(len(blocks),1000 if group=='simulation' else 64)
            for k in sorted(rng.sample(range(len(blocks)),count)):
                name,j,lines=blocks[k];label=int(lines[0].split(b',')[-1]);assert label in (0,1)
                save(group,scene,typ,name,j,label,lines)
    for p in sorted(new.glob('*/queries/*.csv')):
        scene=p.parent.parent.name;typ=p.stem[-2:]
        data=p.read_bytes();mark(p,data);lines=data.splitlines()
        labelpath=p.parent.parent/'mma_bool'/(p.stem+'_mma_bool.json')
        data=labelpath.read_bytes();mark(labelpath,data);labels=json.loads(data)
        assert all(type(x)==bool for x in labels) and len(labels)*8==len(lines)
        selected={}
        for j in sorted(rng.sample(range(len(labels)),min(len(labels),128))):
            idx=save('scalable',scene,typ,p.name,j,labels[j],lines[j*8:j*8+8])
            if labels[j]:selected[j]=idx
        rootfile=p.parent.parent/'roots'/(p.stem+'_roots.tar.gz')
        if selected and rootfile.exists():
            mark(rootfile,rootfile.read_bytes())
            with tarfile.open(rootfile) as tar:
                for member in tar:
                    m=re.fullmatch(p.stem+r'_q(\d+)_roots.wxf',Path(member.name).name)
                    if m and int(m[1]) in selected:
                        idx=selected[int(m[1])];b=tar.extractfile(member).read();(I/'roots'/f'{idx}.wxf').write_bytes(b);roots.append((idx,member.name,sha(b)))
def table(path,head,rows):
    with path.open('w') as f:
        w=csv.writer(f);w.writerow(head.split());w.writerows(rows)
table(I/'queries.csv','id collection scene type file source_index truth rounded geo_sha256',records)
table(P/'dataset-files.csv','file sha256 bytes',sources);table(P/'root-members.csv','id source_member sha256',roots)
print(len(records),'selected queries;',len(roots),'positive reference files;',sum(r[-2] for r in records),'rounded coordinates')
