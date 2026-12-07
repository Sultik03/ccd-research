"""Decision tables with separate timing-panel definitions and exact TOI comparisons."""
from pathlib import Path
from fractions import Fraction
import numpy as np
import pandas as pd
from timing import preflight
R=Path('results')
def read(name):return pd.read_csv(R/(name+'.csv'),float_precision='round_trip')
def analyze():
    q=pd.read_csv('inputs/queries.csv').set_index('id').join(read('features').set_index('id'))
    q['heldout']=q.scene.isin(['mat-twist','cow-heads','puffer-ball','rod-twist'])
    T=read('timings');a=T[T['round']<5].groupby('id')[['bfs_ns','dfs_ns']].median()
    b=T[T['round']>=5].groupby('id')[['bfs_ns','dfs_ns']].median()
    q['time_panel']=np.where(q.index.isin(b.index),'paired','extended')
    ext=read('extended');mech=['bfs','dfs']
    for m,key in enumerate(mech):
        d=preflight(m);q[key+'_ns']=b[key+'_ns'];q[key+'_status']=d.status;q[key+'_hit']=d.hit;q[key+'_toi']=d.toi;q[key+'_output_tol']=d.output_tolerance
        for r in ext[ext.method==m].itertuples():
            q.loc[r.id,key+'_status']=r.status
            if r.status=='ok':
                q.loc[r.id,[key+'_ns',key+'_hit',key+'_toi',key+'_output_tol']]=[r.solver_ns,r.hit,r.toi,r.output_tolerance]
        q[key+'_fn']=(q[key+'_hit']==0)&(q.truth==1)
        q[key+'_fp']=(q[key+'_hit']==1)&(q.truth==0)
    refs=read('references');ind=read('independent')
    bounds={int(r.id):(Fraction(r.lower),Fraction(r.upper),'WXF') for r in refs.itertuples() if r.status=='ok'}
    for r in ind[ind.exact_status=='hit'].itertuples():
        lo,hi=Fraction(r.lower),Fraction(r.upper)
        if r.id in bounds:
            a0,b0,_=bounds[r.id];assert max(lo,a0)<=min(hi,b0)
        else:bounds[r.id]=(lo,hi,'independent')
    ts=[]
    for i,(lo,hi,ref) in bounds.items():
        assert q.loc[i,'truth']==1
        for name in mech:
            row=q.loc[i];hit=row[name+'_hit'];t=row[name+'_toi']
            if np.isnan(hit):stat='unavailable'
            elif not hit:stat='miss'
            elif not np.isfinite(t) or not (0<=t<=1):stat='invalid'
            elif Fraction(float(t))>hi:stat='late'
            elif Fraction(float(t))<=lo:stat='conservative'
            else:stat='indeterminate'
            ts.append((i,name,ref,stat,t,float(lo),float(hi),float((lo+hi)/2)-t if hit==1 else np.nan))
    pd.DataFrame(ts,columns='id method reference status toi ref_lo_display ref_hi_display early_delta'.split()).to_csv(R/'toi_audit.csv',index=False)
    times=q[['bfs_ns','dfs_ns']].to_numpy();mincost=q[['bfs_ns','dfs_ns']].min(axis=1)
    # All missing BFS calls ran beyond 2 s with no memory limit on the initial retry, while DFS completed below 1 ms.
    missing=q.bfs_ns.isna()
    assert q.dfs_ns.notna().all() and (q.loc[missing,'dfs_ns']<2e9).all()
    q['bfs_floor_ns']=q.bfs_ns.fillna(2e9)
    q['oracle_ns']=mincost
    q['journal_action']=np.where(q.bfs_ns<q.dfs_ns,0,1)
    fl=q.time_panel=='paired'
    q['ranking_action']=q.journal_action
    q.loc[a.index,'ranking_action']=(a.dfs_ns<a.bfs_ns).astype(int)
    q['rank_ns']=np.where(q.ranking_action,q.dfs_ns,q.bfs_ns)
    q['angular_action']=(~((q.type=='ee')&(q.length_ratio2>0)&(q['shape']<=np.finfo(float).eps))).astype(int)
    q['angular_ns']=np.where(q.angular_action,q.dfs_ns,q.bfs_ns)
    q['bfs_faster']=q.bfs_floor_ns<q.dfs_ns;q['dfs_faster']=q.dfs_ns<q.bfs_floor_ns
    q['clear_bfs']=q.bfs_floor_ns*1.10<q.dfs_ns;q['clear_dfs']=q.dfs_ns*1.10<q.bfs_floor_ns
    q['agreed_direction']=np.nan
    q.loc[a.index,'agreed_direction']=((a.bfs_ns<a.dfs_ns)==(b.bfs_ns<b.dfs_ns)).astype(float)
    q['advantage_ns']=np.abs(q.bfs_floor_ns-q.dfs_ns)
    q['winner_ratio_floor']=np.maximum(q.bfs_floor_ns,q.dfs_ns)/mincost
    # Output-exact diagnostic; label matching cannot be applied at selection time.
    checked=pd.DataFrame(ts,columns='id method ref status toi lo hi delta'.split())
    mask=np.array([q.bfs_hit==q.truth,q.dfs_hit==q.truth]).T
    for m,method in enumerate(mech):
        bad=checked.loc[(checked.method==method)&(checked.status!='conservative'),'id'];mask[bad,m]=False
    scores=np.where(mask,times,np.nan)
    q['empirical_exact_oracle_ns']=pd.DataFrame(scores).min(axis=1).values
    q.to_csv(R/'per_query.csv')
    def summarize(g):
        bf=g.bfs_floor_ns.sum();df=g.dfs_ns.sum();oracle=g.oracle_ns.sum()
        return dict(n=len(g),truth=int(g.truth.sum()),bfs_missing=int(g.bfs_ns.isna().sum()),bfs_floor_s=bf/1e9,dfs_s=df/1e9,
                    raw_oracle_s=oracle/1e9,replayed_rank_estimate_s=g.rank_ns.sum()/1e9,
                    gain_best_pct=100*(1-oracle/min(bf,df)),bfs_wins=int(g.bfs_faster.sum()),dfs_wins=int(g.dfs_faster.sum()),
                    bfs_over10=int(g.clear_bfs.sum()),dfs_over10=int(g.clear_dfs.sum()),median_win_ratio=g.winner_ratio_floor.median(),
                    dfs_p50_us=g.dfs_ns.median()/1e3,dfs_p95_us=g.dfs_ns.quantile(.95)/1e3,dfs_p99_us=g.dfs_ns.quantile(.99)/1e3,
                    bfs_completed_p50_us=g.bfs_ns.median()/1e3,bfs_completed_p95_us=g.bfs_ns.quantile(.95)/1e3,bfs_completed_p99_us=g.bfs_ns.quantile(.99)/1e3,
                    angular_estimate_s=g.angular_ns.sum()/1e9,ranking_agreement=g.agreed_direction.mean(),
                    bfs_fn=g.bfs_fn.sum(),dfs_fn=g.dfs_fn.sum(),bfs_fp=g.bfs_fp.sum(),dfs_fp=g.dfs_fp.sum(),
                    strict_oracle_available=g.empirical_exact_oracle_ns.notna().sum())
    groups={'all':q,'paired':q[fl],'extended':q[~fl],'heldout':q[q.heldout],'other_scenes':q[~q.heldout],
            'excluding_two':q[~q.index.isin([4022,4027])],'unique_geometry_type':q.drop_duplicates(['type','geo_sha256'])}
    for key in ('collection','scene','type'):
        groups.update({key+'/'+str(n):g for n,g in q.groupby(key)})
    for name,g in q.groupby(['collection','type']):groups['family/'+'/'.join(name)]=g
    for name,g in q.groupby(['collection','type','heldout']):groups['split/'+'/'.join(map(str,name))]=g
    out=[dict(group=name,**summarize(g)) for name,g in groups.items()]
    pd.DataFrame(out).to_csv(R/'summary.csv',index=False)
    sets={'angle':pd.cut(q['shape'],[-1,np.finfo(float).eps,1e-6,.01,.5,1.001]),
          'motion_to_scale':pd.cut(q.motion2/q.scale2.replace(0,np.nan),[-1,.001,.1,1,np.inf]),
          'initial_boxes':np.where(q.separation2==0,'overlap','separate'),'swept_boxes':np.where(q.swept_gap2==0,'overlap','separate')}
    bands=[]
    for col,groups in sets.items():
        for (typ,grp),g in q.groupby([q.type,groups],observed=True):
            bands.append(dict(primitive=typ,feature=col,band=str(grp),**summarize(g)))
    pd.DataFrame(bands).to_csv(R/'geometry_bands.csv',index=False)
if __name__=='__main__':analyze()
