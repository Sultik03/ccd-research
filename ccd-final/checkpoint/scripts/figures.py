"""Generate the checkpoint figures from newly measured outputs."""
import argparse
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--numerical',type=Path,default=root/'raw/numerical')
parser.add_argument('--processed',type=Path,default=root/'processed')
parser.add_argument('--output',type=Path,default=root/'figures')
args=parser.parse_args()
out=args.output
out.mkdir(exist_ok=True,parents=True)
rows=[l.split() for l in (args.numerical/'cex.txt').read_text().splitlines()[1:]]
k=[int(r[0]) for r in rows]
fig,axs=plt.subplots(1,3,figsize=(10,2.8),sharey=True,layout='constrained')
for i,(ax,title) in enumerate(zip(axs,['Automatic','Published Eq. 5','Experimental linear'])):
    hit=np.array([bool(int(r[2+2*i])) for r in rows])
    t=np.array([float(r[3+2*i]) for r in rows])
    pos=np.arange(len(rows))
    ax.axhline(.5,ls='--',lw=1,color='#34465a')
    ax.scatter(pos[hit],t[hit],s=32,c='#08766a',zorder=3)
    ax.scatter(pos[~hit],[-.09]*sum(~hit),s=36,marker='x',c='#ac3d26')
    ax.set_xticks(pos,[str(x) for x in k],fontsize=8,rotation=45)
    ax.set_yticks([-.09,0,.25,.5],['Miss','0','0.25','0.5'])
    ax.set_ylim(-.14,.55)
    ax.set_title(title,fontsize=11,loc='left')
    ax.spines[['top','right']].set_visible(False)
axs[0].set_ylabel('Returned time')
fig.supxlabel('Power-of-two scale exponent k (categorical spacing)',fontsize=10)
fig.savefig(out/'scale-contacts.png',dpi=200)
plt.close(fig)
p=args.processed/'summary.json'
if p.exists():
    s=json.loads(p.read_text())['heldhard']
    keys=['dispatch_saved_pct','tape_saved_pct','dummy_saved_pct']
    names=['Once-per-query oracle','Teacher-axis replay','Replay + dummy score']
    fig,ax=plt.subplots(figsize=(7.7,2.25),layout='constrained')
    for i,key in enumerate(keys):
        v=s[key]
        ax.plot([v['min'],v['max']],[i,i],lw=2.5,color='#8db8b4')
        ax.scatter(v['median'],i,s=48,c='#075d56',zorder=3)
    ax.set_yticks(range(3),names); ax.invert_yaxis()
    ax.axvline(0,color='#48576b',lw=.9)
    ax.set_xlabel('Paired wall-time saving (%)   •   median and range of seven rounds')
    ax.spines[['top','right','left']].set_visible(False)
    fig.savefig(out/'timing-ranges.png',dpi=200)
    plt.close(fig)
