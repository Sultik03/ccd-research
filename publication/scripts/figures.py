"""Produce two IEEE-sized vector figures from paired runtime results."""
import sys
from pathlib import Path
import pandas as pd,numpy as np,matplotlib
matplotlib.use('Agg')
import os
os.environ.setdefault("SOURCE_DATE_EPOCH","0")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
P,D=map(Path,sys.argv[1:3]); D.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42})
sets=[pd.read_csv(P/f) for f in ['archive-paired.csv','independent-paired.csv']]
col=['#23527a','#b14f29']; panels=['full','hard']; labels=['Pooled','Golf-ball','Puffer-ball','Rod-twist']
with PdfPages(D/'ccd-audit-figures.pdf') as pdf:
    fig,axes=plt.subplots(1,2,figsize=(7.05,2.65),sharey=True)
    for k,ax in enumerate(axes):
        for j,df in enumerate(sets):
            q=df[(df.subset==panels[k])&(df.method=='selected')&(df.ref=='B6')].set_index('scene').loc[[s.lower() for s in labels]]
            y=np.arange(len(q))+(-.11 if j==0 else .11)
            ax.errorbar(q['median'],y,xerr=[q['median']-q.q25,q.q75-q['median']],fmt=['o','s'][j],ms=4,color=col[j],capsize=2,lw=1.5,label=['Archive · Xeon','Audit · EPYC'][j])
        ax.axvline(1,color='#575c62',ls='--',lw=1)
        ax.set_title(['Full workload','Hard decile'][k],fontweight='bold');ax.set_xlim(.45,1.33);ax.set_xlabel('Learned time / default time')
        ax.set_yticks(range(4),labels);ax.grid(axis='y',alpha=.15)
    axes[0].invert_yaxis();fig.legend(*axes[0].get_legend_handles_labels(),loc='lower center',ncol=2,frameon=False);fig.subplots_adjust(left=.14,right=.98,bottom=.29,top=.88,wspace=.1)
    pdf.savefig(fig);fig.savefig(D/'scene-runtime.pdf');plt.close(fig)
    f,axs=plt.subplots(1,2,figsize=(7.05,2.65),gridspec_kw={'width_ratios':[1.08,1]})
    t=pd.read_csv(P/'matched-tape-times.csv');t=t[t['round']>0].copy();t['sub']=t.scene.str.split('|').str[-1];t['time']=t.ns/t.loops;t=t.groupby(['sub','round','method']).time.sum().unstack()
    a=t.loc['full'];r=a.div(a.B6,axis=0)
    ix=['tape-default','tape-teacher','tape-learned','selected'];ax=axs[0]
    for y,k in enumerate(ix):
        ax.scatter(r[k],y+np.linspace(-.12,.12,len(r)),s=11,color='#9aabbb');ax.scatter(r[k].median(),y,s=25,marker='D',color=col[0])
    ax.set_yticks(range(4),['Default tape','Teacher tape','Learner tape','Live learner']);ax.invert_yaxis();ax.axvline(1,color='#575c62',ls='--',lw=1);ax.set_xlabel('Time / live default');ax.set_title('Full workload',fontweight='bold')
    q=pd.read_csv(P/'matched-control.csv');q=q[q.scene=='pooled'];ax=axs[1]
    for j,(m,lab) in enumerate([('own tape budget ns','Budget'),('learner live minus own tape ns','Live increment')]):
        v=q[q.metric==m].set_index('subset').loc[panels];yy=np.arange(2)+(-.1 if j==0 else .1)
        ax.errorbar(v['median'],yy,xerr=[v['median']-v.q25,v.q75-v['median']],fmt=['o','s'][j],ms=4,lw=1.5,capsize=2,color=col[j],label=lab)
    ax.set_yticks(range(2),['Full','Hard']);ax.set_ylim(1.5,-.48);ax.set_xlim(0,105);ax.set_xlabel('ns per learner split');ax.set_title('Matched learner trajectory',fontweight='bold');ax.legend(fontsize=7,frameon=False,loc='lower left');f.subplots_adjust(left=.13,right=.98,bottom=.23,top=.88,wspace=.5)
    pdf.savefig(f);f.savefig(D/'replay-cost.pdf');plt.close(f)
