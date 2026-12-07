"""Check the selected handcrafted geometry and labels against the separate NYU release."""
import csv,gzip,hashlib,json,struct,subprocess,tarfile
from collections import defaultdict
from pathlib import Path
import pandas as pd
from fractions import Fraction as F
def main():
    p=Path('notes/nyu-handcrafted.tar.gz')
    if not p.exists():subprocess.run(['curl','-fLsS','--retry','3','https://archive.nyu.edu/bitstream/2451/61519/2/ccd-queries-handcrafted.tar.gz','-o',p],check=True)
    entries=defaultdict(set);count=0
    with tarfile.open(p) as a:
        for m in a:
            if not m.isfile() or not m.name.endswith('.csv'):continue
            parts=Path(m.name).parts;folder=parts[-2];typ={'edge-edge':'ee','vertex-face':'vf'}.get(folder)
            if typ is None:continue
            rows=a.extractfile(m).read().splitlines();assert len(rows)%8==0
            for j in range(0,len(rows),8):
                block=[list(map(int,r.split(b','))) for r in rows[j:j+8]]
                assert len(set(r[-1] for r in block))==1
                v=[F(r[k],r[k+1]) for r in block for k in (0,2,4)]
                assert all(F(float(x))==x for x in v)
                h=hashlib.sha256(struct.pack('<24d',*map(float,v))).hexdigest()
                entries[(parts[-3],typ,h)].add(block[0][-1]);count+=1
    q=pd.read_csv('inputs/queries.csv').query('collection=="constructed"')
    with open('results/nyu_overlap.csv','w') as f:
        w=csv.writer(f);w.writerow(['id','matching_geometry','matching_label','conflicting_labels'])
        for r in q.itertuples():
            vals=entries.get((r.scene,r.type,r.geo_sha256),set())
            w.writerow([r.id,int(bool(vals)),int(r.truth in vals),int(len(vals)>1)])
    Path('provenance/nyu_handcrafted.json').write_text(json.dumps({'url':'https://archive.nyu.edu/bitstream/2451/61519/2/ccd-queries-handcrafted.tar.gz','sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'all_query_records':count,'unique_scene_type_geometries':len(entries)},indent=2))
if __name__=='__main__':main()
