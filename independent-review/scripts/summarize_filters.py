# Summarize filter_harness CSV output (Claude review). Usage: python3 -I summarize_filters.py run.csv [--rows]
# spdlog writes "overflow occured" to stdout immediately before the CSV row of the call that hit it;
# we attribute each such line to the next CSV row (precision-limit return).
import sys, csv, io, collections, statistics
rows = []; pending = 0
for line in open(sys.argv[1]):
    if line.startswith('['):
        pending += 'overflow' in line; continue
    if line.startswith('id,'): hdr = line.strip().split(','); continue
    r = dict(zip(hdr, line.strip().split(','))); r['overflow'] = pending; pending = 0; rows.append(r)
by = collections.OrderedDict()
for r in rows: by.setdefault(r['filter'], []).append(r)
print(f"{'filter':7} {'n':>4} {'hits':>5} {'miss':>5} {'late':>5} {'toi=0':>6} {'ovfl':>5} {'lead_med':>11} {'lead_p95':>11} {'lead_max':>11}")
for f, rs in by.items():
    leads = sorted(float(r['lead']) for r in rs if r['lead'] != 'nan')
    q = lambda p: leads[min(len(leads)-1, int(p*len(leads)))] if leads else float('nan')
    print(f"{f:7} {len(rs):4d} {sum(int(r['hit']) for r in rs):5d} {sum(int(r['miss']) for r in rs):5d} "
          f"{sum(int(r['late']) for r in rs):5d} {sum(int(r['toi_zero']) for r in rs):6d} {sum(r['overflow']>0 for r in rs):5d} "
          f"{q(0.5):11.4g} {q(0.95):11.4g} {(leads[-1] if leads else float('nan')):11.4g}")
if '--rows' in sys.argv:
    ids = list(dict.fromkeys(r['id'] for r in rows))
    print("id," + ",".join(by.keys()))
    for i in ids:
        cells = []
        for f in by:
            r = next(x for x in by[f] if x['id'] == i)
            cells.append(('MISS' if r['miss'] == '1' else (f"{float(r['toi']):.6g}" + ('*OVF' if r['overflow'] else ''))))
        print(i + "," + ",".join(cells))
