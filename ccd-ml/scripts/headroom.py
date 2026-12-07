"""Actual native headroom timings on a deterministic random panel in each scene."""
from common import *
rng=np.random.default_rng(520612)
lines=[];tapes=[]
for rep in range(8):
    for scene,z in q[q.headroom_sample].groupby('scene'):
        panel=ids('oracle',z.iloc[rng.permutation(len(z))],True)
        for mode in rng.permutation([0,3,5,20,21,22]):
            raw=native(panel,int(mode),'per')
            for line in raw.splitlines():lines.append(f'{rep},{scene},{mode},'+line+'\n')
        for mode in rng.permutation([0,5,6,11]):
            ns,h,checksum,b=native(panel,int(mode),'batch',loops=3).strip().split(',')
            tapes.append((rep,scene,mode,len(z),3,ns,h,checksum,b))
pd.DataFrame(tapes,columns='round scene mode n loops ns hits checksum tape_bytes'.split()).to_csv(R/'tape-times.csv',index=False)
import gzip
with gzip.open(R/'oracle-times.csv.gz','wt') as f:
    f.write('round,scene,mode,row,ns,repeats,hit,toi,tol,checksum\n');f.writelines(lines)
