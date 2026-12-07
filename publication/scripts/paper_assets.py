"""Build the paper tables and figures entirely from the frozen evidence."""
import argparse
import csv
import os
import subprocess
import sys
from pathlib import Path
import pandas as pd
from frozen import PUB,selection

def render_table(out,name,columns,rows,spec):
    with (out/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(columns);w.writerows(rows)
    lines=[r'\begin{tabular}{'+spec+'}',r'\toprule',' & '.join(columns)+r' \\',r'\midrule']
    for row in rows:lines.append(' & '.join(map(str,row))+r' \\')
    (out/(name+'.tex')).write_text('\n'.join(lines+[r'\bottomrule',r'\end{tabular}','']))

def ratios(t):
    t=t[t['round']>0].copy()
    t[['scene_id','subset']]=t.scene.str.split('|',expand=True)
    t['time']=t.ns/t.loops
    a=t.groupby(['subset','round','method']).time.sum().unstack()
    return a.div(a.B6,axis=0).groupby(level='subset').median()

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('out',type=Path);a=ap.parse_args()
    out=a.out;out.mkdir(parents=True,exist_ok=True)
    ev=PUB/'evidence/audit';raw=PUB/'evidence/archive'
    xeon=ratios(pd.read_csv(raw/'e12-test-times.csv'));epyc=ratios(pd.read_csv(ev/'replication-times.csv'))
    work=pd.read_csv(ev/'work.csv').query("scene=='pooled'").set_index(['method','subset'])
    ml='selected:'+selection()[1]['id']
    rows=[]
    for label,k,x,y in [('Default','B6','B6','B6'),('Smear','smear',None,'B3'),('Analytical','teacher','B5-live','B5'),('Fast teacher','teacher','fast-teacher',None),('Learned','selected',ml,'selected'),('Teacher tape','teacher','tape(not deployable)','tape')]:
        def pair(table,method):return '---' if method is None else ' / '.join(f'{table.at[s,method]:.3f}' for s in ['full','hard'])
        rows.append([label,*[int(work.at[(k,s),'tests']) for s in ['full','hard']],pair(xeon,x),pair(epyc,y)])
    render_table(out,'runtime-work',['Policy','Full tests','Hard tests','Xeon F/H','EPYC F/H'],rows,'lrrrr')
    quality=pd.read_csv(ev/'quality.csv').query("scene=='pooled'").set_index(['method','subset'])
    rows=[]
    for k,label in [('B6','Default'),('smear','Smear'),('teacher','Analytical'),('selected','Learned')]:
        f=quality.loc[k,'full'];h=quality.loc[k,'hard']
        rows.append([label,int(f.fp),f'{f.lead_p50:.6f}',f'{f.lead_p95:.6f}',f'{h.lead_p95:.6f}',int(f.earlier_gt1e6)])
    render_table(out,'toi-quality',['Policy','Neg. hits','Median','Full p95','Hard p95','Earlier'],rows,'lrrrrr')
    v=pd.read_csv(ev/'native-validation-agreement.csv').iloc[1];on=pd.read_csv(ev/'validation-on-policy.csv').iloc[-1]
    test=pd.read_csv(ev/'native-test-agreement.csv.gz')
    correct=test.teacher==test.choice;dev=test.teacher!=test.base
    rows=[['Validation, teacher path',int(v.matches),int(v.states),f'{v.matches/v.states:.5f}',f'{v.correct_devs/v.devs:.5f}'],
          ['Validation, learner path',int(on.matches),int(on.states),f'{on.agreement:.5f}',f'{on.recall:.5f}'],
          ['Test, learner path',int(test.loc[correct,'count'].sum()),int(test['count'].sum()),f'{test.loc[correct,"count"].sum()/test["count"].sum():.5f}',f'{test.loc[dev&correct,"count"].sum()/test.loc[dev,"count"].sum():.5f}']]
    render_table(out,'imitation',['Population','Matches','States','Agreement','Dev. recall'],rows,'lrrrr')
    env=dict(os.environ,SOURCE_DATE_EPOCH='0',PYTHONDONTWRITEBYTECODE='1')
    subprocess.run([sys.executable,PUB/'scripts/figures.py',ev,out],env=env,check=True)
if __name__=='__main__':main()
