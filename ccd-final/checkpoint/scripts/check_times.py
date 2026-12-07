"""Check regenerated root enclosures against native TOIs. Resolve undecodable initial contacts exactly."""
from fractions import Fraction as F
import csv
import json
from pathlib import Path
import sys
import numpy as np
r,coords,out=map(Path,sys.argv[1:])
query=list(csv.DictReader((r/'queries.csv').open()))
geometry=json.loads(coords.read_text())
def minus(a,b):
    return [x-y for x,y in zip(a,b)]
def dot(a,b):
    return sum(x*y for x,y in zip(a,b))
def inside_initial(raw):
    v=list(map(F,raw))
    p,a,b,c=[v[i:i+3] for i in range(0,12,3)]
    d,e,f=minus(b,a),minus(c,a),minus(p,a)
    dd,ee,de,df,ef=dot(d,d),dot(e,e),dot(d,e),dot(d,f),dot(e,f)
    den=dd*ee-de*de
    if den:
        u,v=(ee*df-de*ef)/den,(dd*ef-de*df)/den
        return u>=0 and v>=0 and u+v<=1 and all(u*x+v*y==z for x,y,z in zip(d,e,f))
    for x,y in ((a,b),(b,c),(c,a)):
        edge,delta=minus(y,x),minus(p,x)
        if not any(edge):
            if not any(delta):return True
        else:
            i=next(i for i,x in enumerate(edge) if x)
            s=delta[i]/edge[i]
            if 0<=s<=1 and all(s*x==y for x,y in zip(edge,delta)):return True
    return False
times={}
fallback=[]
for item in csv.DictReader((r/'times_reference.csv').open()):
    key=item['id']
    if item['status']=='ok':
        times[key]=tuple(map(F,[item['lower'],item['upper']]))
    else:
        assert inside_initial(geometry[key]),(key,item)
        times[key]=(F(0),F(0))
        fallback.append([key,item['status'],'exact point in triangle at t=0'])
assert set(times)=={q['id'] for q in query if q['group']!='stress' and int(q['label'])}
with (out/'reference-fallback.csv').open('w') as f:
    w=csv.writer(f); w.writerow(['id','decoder_status','independent_verification']);w.writerows(fallback)
with (out/'toi-quality.csv').open('w') as f:
    w=csv.writer(f);w.writerow(['method','reference','miss','late','unresolved_within_bracket','median_lead','p95_lead','max_lead'])
    for mode in ('base','rt','ru','rv','time2','space2','look'):
        leads=[]; miss=late=overlap=0
        for row in csv.DictReader((r/('count_'+mode+'.csv')).open()):
            key=query[int(row['row'])]['id']
            if key not in times:continue
            if int(row['hit'])==0:
                miss+=1; continue
            lo,hi=times[key]
            t=F.from_float(float(row['toi']))
            late+=t>hi
            overlap+=lo<t<=hi
            leads.append(float((lo+hi)/2-t))
        w.writerow([mode,len(times),miss,late,overlap,*np.quantile(leads,[.5,.95,1])])
