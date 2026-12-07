import csv,hashlib,random
from pathlib import Path
K=Path(__file__).resolve().parent;R=K/'results'
frames={(r['scene'],r['frame']):r for r in csv.DictReader((R/'frames.csv').open())}
with (R/'sample_overlap.csv').open('w') as f:
    w=csv.writer(f);w.writerow(['scene','frame','queries_byte_identical','labels_byte_identical'])
    for p in sorted(Path('Sample-Scalable-CCD-Data').glob('*/queries/*vf.csv')):
        s=p.parent.parent.name;i=p.stem[:-2];a=frames[s,i]
        label=p.parent.parent/'mma_bool'/(p.stem+'_mma_bool.json')
        w.writerow([s,i,int(hashlib.sha256(p.read_bytes()).hexdigest()==a['query_sha256']),int(hashlib.sha256(label.read_bytes()).hexdigest()==a['labels_sha256'])])
r=list(csv.DictReader((R/'queries.csv').open()))
rng=random.Random(19031); ids=rng.sample(range(len(r)),256)
Path('derived/scale.ids').write_text(''.join(f'{i}\n' for i in ids))
