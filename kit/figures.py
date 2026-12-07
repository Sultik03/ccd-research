from pathlib import Path
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
K=Path(__file__).resolve().parent;R=K/'results';F=K/'figures';F.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#92a6aa','axes.labelcolor':'#203b45','xtick.color':'#304b54','ytick.color':'#304b54','pdf.fonttype':42,'svg.fonttype':'none'})
teal='#087b75'; navy='#243f55';orange='#bb5a2b'
def save(fig,n):
    fig.savefig(F/(n+'.pdf'),bbox_inches='tight',pad_inches=.10)
    fig.savefig(F/(n+'.png'),dpi=200,bbox_inches='tight',pad_inches=.10);plt.close(fig)
# Main paired runtime. Show all seven repeat ranges.
a=pd.read_csv(R/'timing_summary.csv')
fig,ax=plt.subplots(figsize=(7.4,2.65))
labels=['Scaled width','Double time weight','Double spatial weights','Online lookahead']
modes=[('original','base'),('policy','time2'),('policy','space2'),('policy','look')]
for off,g,col,marker,lab in [(-.14,'main',navy,'o','Primary sample'),(.14,'heldhard',teal,'s','Held-out difficult queries')]:
    rows=[a[(a.group==g)&(a.build==bb)&(a['mode']==m)].iloc[0] for bb,m in modes]
    y=np.arange(4)+off;center=np.array([r.ratio for r in rows]);lo=np.array([r['min'] for r in rows]);hi=np.array([r['max'] for r in rows])
    ax.errorbar(center,y,xerr=[center-lo,hi-center],fmt=marker,color=col,ms=5,label=lab,elinewidth=1.3,capsize=2)
ax.axvline(1,c='#7b9094',lw=.9,ls='--');ax.set_yticks(range(4),labels);ax.invert_yaxis()
ax.set_xlim(.8,3.03);ax.set_xlabel('Wall time divided by unmodified default wall time');ax.grid(axis='x',alpha=.16);ax.legend(loc='upper center',bbox_to_anchor=(.48,1.26),ncol=2,frameon=False)
fig.subplots_adjust(left=.24,right=.98,bottom=.22,top=.84);save(fig,'runtime')
fig,ax=plt.subplots(figsize=(7.2,3.15))
c=pd.read_csv(R/'census.csv.gz',usecols=['scene','nodes'],dtype={'scene':'category','nodes':'int32'})
older=pd.read_csv(R/'other_count_base.csv').nodes
for label,v,col,ls in [('Full NYU benchmark',c.nodes,teal,'-'),('Older simulation sample',older,orange,'--')]:
    u,ct=np.unique(v,return_counts=True);idx=np.r_[0,np.cumsum(ct)[:-1]]
    ax.step(u,100*(len(v)-idx)/len(v),where='pre',color=col,lw=2,label=label,ls=ls)
ax.set_xscale('log');ax.set_yscale('log');ax.set_ylim(.00008,150)
ax.set_xlim(.9,6e5);ax.axvline(128,lw=1,ls=':',color=navy);ax.text(150,19,'128-test threshold',color=navy,fontsize=8)
ax.set_xlabel('Enclosure tests per query');ax.set_ylabel('Queries reaching this count (%)');ax.set_yticks([.001,.01,.1,1,10,100],['0.001','0.01','0.1','1','10','100']);ax.grid(which='major',alpha=.17);ax.legend(frameon=False,loc='lower left')
save(fig,'workload')
fig,ax=plt.subplots(figsize=(7.0,2.85))
for mode,color,lab,marker in [(1,navy,'Decision replay','o'),(2,teal,'Replay plus linear inference','s')]:
    vals=[];mins=[];maxs=[]
    for p in [25,50,75,100]:
        filename=f'replay_noise{p}.csv' if p<100 else 'replay_heldhard.csv'
        t=pd.read_csv(R/filename).query('round>0').pivot(index='round',columns='mode',values='ns')
        ratios=100*(1-t[mode]/t[0]);vals.append(ratios.median());mins.append(ratios.min());maxs.append(ratios.max())
    x=np.array([25,50,75,100]) + (-.85 if mode==1 else .85)
    ax.errorbar(x,vals,yerr=[np.array(vals)-mins,np.array(maxs)-vals],fmt=marker+'-',color=color,label=lab,ms=4,capsize=2)
ax.axhline(10,ls='--',c=orange,lw=1);ax.text(26,10.7,'10% target',color=orange,fontsize=8);ax.axhline(0,c='grey',lw=.6)
ax.set_xticks([25,50,75,100]);ax.set_xlabel('Lookahead disagreements followed during trace generation (%)');ax.set_ylabel('Held-out hard time saved (%)');ax.grid(axis='y',alpha=.15);ax.legend(frameon=False,loc='upper left',ncol=1)
save(fig,'replay')
