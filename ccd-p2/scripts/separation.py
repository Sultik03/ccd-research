"""Sufficient separation certificate for binary64 input. Integer arithmetic in an exact common dyadic unit."""
import csv,math
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[1]
x=np.fromfile(P/'data/input.bin','<f8').reshape(-1,28)
def certify(row):
    # Coordinates and delta share the same integer scale. Slab endpoint numerators have another factor of 8.
    ratios=[float(v).as_integer_ratio() for v in [*row[:24],row[24]]]
    scale=max(b for a,b in ratios)
    a=[n*(scale//d) for n,d in ratios]
    start=a[:12];end=a[12:24];threshold=8*a[24]
    last=[8*v for v in start]
    lower=None
    for j in range(1,9):
        new=[(8-j)*b+j*e for b,e in zip(start,end)]
        gap=0
        for k in range(3):
            p=(last[k],new[k]); faces=last[k+3::3]+new[k+3::3]
            gap=max(gap,min(p)-max(faces),min(faces)-max(p))
        lower=gap if lower is None else min(gap,lower)
        if lower<=threshold:return False
        last=new
    return True
with (P/'results/separation.csv').open('w') as out:
    w=csv.writer(out);w.writerow(['row','certified_above_distance_tol'])
    for r in csv.DictReader((P/'data/metadata.csv').open()):
        if r['label']=='0':
            i=int(r['row']);w.writerow([i,int(certify(x[i]))])
