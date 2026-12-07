"""Dyadic vertex contact that distinguishes Eq. (5) from the default filter."""
from pathlib import Path
from fractions import Fraction as F
import struct,subprocess,csv
K=Path(__file__).resolve().parent;R=K/'results';D=Path('derived')
s=F(1,1024);d=s/2**55
a=(s,0,0);b=(-d,0,0);c=(s,s,0)
vertices=[(-d,0,-s),a,b,c,(-d,0,s),a,b,c]
assert (vertices[0][2]+vertices[4][2])/2==b[2]
assert [F.from_float(float(F(x))) for v in vertices for x in v]==[F(x) for v in vertices for x in v]
(D/'corner.bin').write_bytes(struct.pack('<24d',*(float(x) for v in vertices for x in v)))
(D/'corner.ids').write_text('0\n')
with (R/'corner_filters.csv').open('w') as f:
    subprocess.run(['./scales',D/'corner.bin',D/'corner.ids'],stdout=f,check=True)
for build,mode in [('original','base'),('original','bfs'),('count','look'),('count','base')]:
    with (R/f'corner_{build}_{mode}.csv').open('w') as f:
        subprocess.run([f'build-{build}/bench',D/'corner.bin',D/'corner.ids',mode,'detail'],stdout=f,check=True)
