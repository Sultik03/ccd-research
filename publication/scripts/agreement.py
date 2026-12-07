"""Regenerate independent teacher-state and on-policy agreement using frozen parameters."""
from pathlib import Path
from frozen import PUB,REPO,require,selection
import sys, numpy as np, pandas as pd, subprocess as sp, io, os
B,data,O=map(lambda p:Path(p).resolve(),sys.argv[1:4])
require(not O.is_relative_to(REPO),'use a scratch output directory')
O.mkdir(exist_ok=True,parents=True)
A=PUB
I=data/'input.bin'
C=pd.read_csv(data/'cohort.csv.gz',keep_default_na=False)
_,sel=selection();model=A/sel['path']
os.environ.update(CCD_FEATURES=sel['features'],CCD_LAYOUT=sel['layout'],FIN_WARM=str(sel['warm']))
def path_for(tag,rows):
    path=O/(tag+'.ids');path.write_text(''.join(f'{k}\n' for k in rows));return path
def cmd(binary,ids,mode,action,m):
    return [str(B/binary),str(I),str(ids),str(mode),action,str(m),'1']
def cls(x,m,b,tree):
    F,T,V=tree
    j=np.zeros(len(b),dtype=int)
    for _ in range(int(np.log2(len(V)))): j=2*j+1+(x[np.arange(len(b)),F[j]]>T[j])
    v=V[j-len(F)];pred=b.copy()
    for a in range(3):
        use=((m>>a)&1).astype(bool)&(v[:,a]>v[np.arange(len(b)),pred]);pred[use]=a
    return pred
def load(p):
    lines=p.read_text().splitlines();n=2**int(lines[0])-1
    ff=np.array([l.split() for l in lines[1:1+n]],float)
    return ff[:,0].astype(int),ff[:,1],np.array([l.split() for l in lines[1+n:]],float)
for part in ['valid','test']:
    z=C[C.part==part]
    rows=path_for(part,z.row)
    if part=='test':
        p=sp.Popen(cmd('normal',rows,35,'trace',model),stdout=sp.PIPE,text=True);next(p.stdout)
        from collections import Counter
        counts=Counter()
        for line in p.stdout:
            row,step,base,mask,teacher,choice,_=line.split(',',6)
            counts[(int(row),base,teacher,choice)]+=1
        assert p.wait()==0
        data=pd.DataFrame([(*k,n) for k,n in counts.items()],columns=['row','base','teacher','choice','count'])
        data.to_csv(O/'native-test-agreement.csv.gz',index=False)
        data=data.merge(z[['row','scene']],on='row')
        for sc,g in [('all',data),*data.groupby('scene')]:
            print('native learner-trajectory agreement',sc,int(g.loc[g.teacher==g.choice,'count'].sum()),int(g['count'].sum()),flush=True)
        continue
    rng=np.random.default_rng(12)
    selected=[]
    for sc,g in z.groupby('scene'):
        split=g.loc[g.splits>0,'row'].values
        selected+=sorted(rng.choice(split,min(600,len(split)),replace=False).tolist())
    p=sp.Popen(cmd('normal',path_for('valid-teacher',selected),30,'trace','-'),stdout=sp.PIPE,text=True)
    fields=p.stdout.readline().strip().split(',')
    import itertools
    samples=[]
    for _,lines in itertools.groupby(p.stdout,lambda l:l.partition(',')[0]):
        lines=list(lines)
        ix=np.sort(rng.choice(len(lines),400,replace=False)) if len(lines)>400 else range(len(lines))
        samples.extend(lines[i] for i in ix)
    assert p.wait()==0
    d=pd.read_csv(io.StringIO(','.join(fields)+'\n'+''.join(samples)),float_precision='round_trip')
    rowsout=[]
    for name in ['F6-round0-d6.flat',model.name]:
        pred=cls(d[[f'f{i}' for i in range(13)]].values,d['mask'].values,d.base.values,load(A/'models/lite'/name))
        match=pred==d.teacher
        print('validation teacher trajectory',name,'matches/states',match.sum(),len(match),'sampled queries/states-bearing',len(selected),d.row.nunique(),flush=True)
        rowsout.append(dict(model=name,states=len(match),matches=match.sum(),devs=(d.teacher!=d.base).sum(),correct_devs=(match&(d.teacher!=d.base)).sum(),false_devs=((pred!=d.base)&~match).sum()))
    pd.DataFrame(rowsout).to_csv(O/'native-validation-agreement.csv',index=False)

rs=[]
for f in ['round0/F13-d6.tree','round2/F13-d6.tree',model.relative_to(A/'models').as_posix()]:
    pr=sp.Popen([B/'normal',I,O/'valid.ids','35' if f.endswith('flat') else '32','trace',A/'models'/f,'1'],stdout=sp.PIPE,text=True,env=dict(os.environ,CCD_LAYOUT='flat' if f.endswith('.flat') else 'pointer',CCD_FEATURES=sel['features'] if f.endswith('.flat') else 'F13'));next(pr.stdout)
    total=match=dev=recall=0
    for line in pr.stdout:
        r,k,b,m,t,a,_=line.split(',',6)
        total+=1;match+=t==a;dev+=t!=b;recall+=t!=b and t==a
    assert pr.wait()==0;rs.append(dict(model=f,states=total,matches=match,agreement=match/total,deviations=dev,recall=recall/dev))
pd.DataFrame(rs).to_csv(O/'validation-on-policy.csv',index=False)
