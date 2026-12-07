"""Offline publication verification. Standard library only. Never fits a model or runs a benchmark."""
import csv
import gzip
import json
from collections import Counter,defaultdict
from pathlib import Path
from statistics import median
from math import isclose
from frozen import PUB,REPO,digest,require,selection

def read(path):
    with (gzip.open(path,'rt') if path.suffix=='.gz' else path.open()) as f:return list(csv.DictReader(f))
def check_manifest(folder):
    for line in (folder/'SHA256SUMS').read_text().splitlines():
        sha,file=line.split('  ',1)
        require(digest(folder/file)==sha,'checksum mismatch '+file)
def time_pairs(file,kept,model):
    rows=read(file); groups=defaultdict(dict)
    for r in rows:
        i=int(r['round']);k=(i,r['scene']);m=r['method']
        require(m not in groups[k],'duplicate timing');groups[k][m]=int(r['ns'])/int(r['loops'])
    methods=set(next(iter(groups.values())))
    require(all(set(g)==methods for g in groups.values()),'incomplete timing block')
    require(set(i for i,s in groups)==set(range(kept+1)),'missing timing round')
    by=defaultdict(list)
    for i in range(1,kept+1):
        for panel in ['full','hard']:
            gg=[(s,g) for (j,s),g in groups.items() if j==i and s.endswith('|'+panel)]
            require(len(gg)==3,'wrong scene count')
            by['pooled',panel].append(sum(g[model] for _,g in gg)/sum(g['B6'] for _,g in gg))
            for s,g in gg:by[s.split('|')[0],panel].append(g[model]/g['B6'])
    return {k:median(v) for k,v in by.items()}
def main():
    check_manifest(REPO);check_manifest(PUB)
    ev=PUB/'evidence/audit';raw=PUB/'evidence/archive';c,sel=selection()
    protocol=json.loads((PUB/'config/protocol.json').read_text())
    for file,expected in protocol['archived_timing_inventory'].items():
        entries=read(raw/file)
        require(len(entries)==expected['rows'] and set(int(r['round']) for r in entries)==set(range(expected['rounds_in_file'])), 'incomplete saved rounds '+file)
        require(sorted({r['method'] for r in entries})==expected['methods'],'missing method '+file)
    z=read(REPO/'ccd-ml/data/splits.csv.gz')
    require(Counter(r['part'] for r in z)==dict(train=10240,valid=2849,test=6144),'split counts')
    for k in ['scene','id','row','geometry_group','sha256']:
        partitions=defaultdict(set)
        for r in z:partitions[r[k]].add(r['part'])
        require(all(len(v)==1 for v in partitions.values()),'partition overlap '+k)
    e12=time_pairs(raw/'e12-test-times.csv',14,'selected:'+sel['id']);rep=time_pairs(ev/'replication-times.csv',8,'selected')
    for actual,target in [(e12,ev/'archive-paired.csv'),(rep,ev/'independent-paired.csv')]:
        reference={(r['scene'],r['subset']):float(r['median']) for r in read(target) if r['method']=='selected' and r['ref']=='B6'}
        require(all(isclose(v,reference[k],abs_tol=1e-12) for k,v in actual.items()),'timing ratio')
    d=read(raw/'e6-test-detail.csv.gz');pan={r['row']:r for r in z if r['part']=='test'};counts=Counter()
    for r in d:
        counts[r['method'],'full']+=int(r['tests'])
        if pan[r['row']]['hard']=='True':counts[r['method'],'hard']+=int(r['tests'])
    k='live:lite/'+Path(sel['path']).name
    require([counts[k,'full'],counts[k,'hard'],counts['B6','full'],counts['B5-exact-teacher','full']]==[3546233,1605818,4408152,3486854],'box totals')
    safety=read(ev/'finalist-safety.csv');good=[r for r in safety if r['method']!='B6' and r['eligible']=='True']
    require({r['method'] for r in good}==set(c),'incomplete finalist safety coverage')
    require(min(good,key=lambda r:float(r['validation_ratio']))['method']==sel['id'],'safety ranking')
    for r in good:
        require((r['n'],r['exact'],r['fallback0'])==('2849','524','23') and all(r[k]=='0' for k in ['miss','indeterminate','late','cert_hits','caps','overflow','invalid','tol_violations']),'validation coverage')
    sampled=Counter()
    for r in read(ev/'trace-samples.csv.gz'):sampled[r['collection']]+=int(r['retained'])
    require(sampled['teacher-valid']==101816 and sampled['teacher-train']==437603 and sum(sampled.values())-sampled['teacher-valid']==3254371,'sample count')
    test=read(ev/'native-test-agreement.csv.gz')
    require(sum(int(r['count']) for r in test if r['teacher']==r['choice'])==1677059 and sum(int(r['count']) for r in test)==1824380,'agreement totals')
    print('PASS: base and release hashes, four finalist configurations, frozen splits, timing ratios, box counts, safety, sampling and agreement.')
if __name__=='__main__':main()
