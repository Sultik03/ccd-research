from pathlib import Path
import pandas as pd,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path('results');G=Path('figures');G.mkdir(exist_ok=True)
q=pd.read_csv(R/'per_query.csv');s=pd.read_csv(R/'summary.csv').set_index('group')
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.titlelocation':'left','figure.facecolor':'white'})
teal='#176b6c';orange='#bd582e';grey='#4c6272'
def save(f,name):
    f.tight_layout()
    for ext in ['png','pdf']:f.savefig(G/(name+'.'+ext),bbox_inches='tight',dpi=175)
    plt.close(f)
f,ax=plt.subplots(1,2,figsize=(9,3.55))
for name,title,color in [('bfs_ns','BFS, completed',orange),('dfs_ns','DFS',teal)]:
    x=np.sort(q[name].dropna().to_numpy()/1000);p=100*np.arange(1,len(x)+1)/len(x)
    ax[0].plot(x,p,label=title,color=color,lw=2)
    ax[1].plot(x,(len(x)-np.arange(len(x)))/len(x),label=title,color=color,lw=2)
for a in ax:a.set_xscale('log');a.set_xlabel('Runtime per query (µs, logarithmic)');a.grid(axis='y',alpha=.2)
ax[0].set_ylabel('Cumulative percent');ax[0].set_title('Most calls are short');ax[0].legend(frameon=False)
ax[1].set_yscale('log');ax[1].set_ylabel('Fraction at or above runtime');ax[1].set_title('The expensive tail spans seconds')
save(f,'runtime_distribution')
f,ax=plt.subplots(figsize=(8,3.1))
names=['all','unique_geometry_type','excluding_two','paired','heldout']
ax.barh(np.arange(len(names)),s.loc[names,'gain_best_pct'],color=[teal,teal,grey,grey,orange])
ax.set_yticks(np.arange(len(names)),['Full sample','Exact geometry duplicates removed','Two cliff-edge queries removed','Both finished in initial timing panel','Four preselected held-out scenes']);ax.invert_yaxis();ax.set_xlim(0,65)
ax.axvline(10,color='#333',ls='--',lw=1)
for j,name in enumerate(names):v=s.loc[name,'gain_best_pct'];ax.text(v+.8,j,f'{v:.2f}%',va='center',fontsize=8)
ax.set_xlabel('Measured oracle saving vs best fixed traversal (%)');ax.grid(axis='x',alpha=.15);save(f,'oracle_by_population')
f,ax=plt.subplots(figsize=(8,3.8))
for typ,marker,c in [('ee','o',teal),('vf','^',orange)]:
    g=q[q.type==typ];ax.scatter(g['shape'].clip(lower=1e-34),g.bfs_floor_ns/g.dfs_ns,s=8,alpha=.32,label=typ.upper(),marker=marker,color=c,rasterized=True)
ax.axhline(1,color='#202a30',lw=1);ax.set_xscale('log');ax.set_yscale('log');ax.grid(axis='y',alpha=.15);ax.set_xlabel('Initial squared sine of edge angle (zero shown at 10⁻³⁴)');ax.set_ylabel('BFS time / DFS time');ax.legend(frameon=False)
save(f,'geometry_and_winner')
f,ax=plt.subplots(figsize=(8,3.4))
for i,(typ,c) in enumerate([('bfs',orange),('dfs',teal)]):
    t=pd.read_csv(R/'toi_audit.csv').query('method==@typ and status=="conservative"');v=t.early_delta.sort_values().to_numpy();ax.plot(np.arange(len(v))/(len(v)-1)*100,v,label=typ.upper(),color=c)
ax.set_yscale('symlog',linthresh=1e-8);ax.set_xlabel('Percentile of independently checked positive queries');ax.set_ylabel('Exact earliest time minus returned time');ax.legend(frameon=False);ax.grid(axis='y',alpha=.2)
save(f,'time_of_impact')
