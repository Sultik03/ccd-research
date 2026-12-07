# Convert CCD Sample-Queries VF CSVs (rational coords + Boolean truth) to filter_harness format (Claude review).
# Usage: python3 -I convert_sample_queries.py SAMPLE_DIR OUT_FILE
# tstar is unknown in this dataset (Boolean only): positives get tstar=1.0 (so 'late' is never flagged,
# only misses are measured); negatives get tstar=inf. Reports any coordinate that is not exactly a double.
import sys, os, glob
from fractions import Fraction as Fr
root, out = sys.argv[1], sys.argv[2]
nonexact = 0; stats = {}
with open(out, 'w') as fo:
    for scene in sorted(os.listdir(root)):
        files = sorted(glob.glob(os.path.join(root, scene, 'vertex-face', '*.csv')))
        if not files: continue
        qs = []
        for fn in files:
            rows = [l.strip().split(',') for l in open(fn) if l.strip()]
            assert len(rows) % 8 == 0, fn
            for q in range(len(rows) // 8):
                R = rows[8*q:8*q+8]; truth = {int(r[6]) for r in R}; assert len(truth) == 1, (fn, q)
                pts = []
                for r in R:
                    for j in range(3):
                        x = Fr(int(r[2*j]), int(r[2*j+1])); f = float(x)
                        if Fr(f) != x: nonexact += 1
                        pts.append(f)
                qs.append((f"{scene}/{os.path.basename(fn)}#{q}", pts, truth.pop()))
        Ms = max(abs(c) for _, p, _ in qs for c in p)
        stats[scene] = (len(qs), sum(t for *_, t in qs), Ms)
        for qid, p, t in qs:
            fo.write(qid + " " + " ".join(c.hex() for c in p) + f" {(1.0 if t else float('inf')).hex()} {(1e-6).hex()} {Ms.hex()}\n")
print("scene, n_vf, n_positive, M_scene")
for s, (n, pos, Ms) in stats.items(): print(f"{s}, {n}, {pos}, {Ms:.4g}")
print("total", sum(v[0] for v in stats.values()), "positives", sum(v[1] for v in stats.values()), "nonexact coords", nonexact)
