from common import *
r=pd.read_csv(R/'oracle-times.csv.gz',float_precision='round_trip')
r['time']=r.ns/r.repeats
# Separate rounds for choosing a policy per query and estimating its cost.
t1=r[r['round'].isin([1,3,5])].pivot_table(index='row',columns='mode',values='time',aggfunc='median')
t2=r[r['round'].isin([2,4,6,7])].pivot_table(index='row',columns='mode',values='time',aggfunc='median')
answers=r[r['round']==1].set_index(['row','mode']);quality=pd.DataFrame(True,index=t1.index,columns=t1.columns)
for i in quality.index:
    base=answers.loc[(i,0)]; ref=q.loc[i]
    for m in quality.columns:
        v=answers.loc[(i,m)]
        ok=v.tol<=base.tol and (ref.label or v.hit<=base.hit) and not(ref.certified_above_tol and v.hit)
        if ref.label:ok=ok and v.hit==1 and v.toi>=base.toi-1e-6
        if ref.lo and v.hit:ok=ok and Fraction(float(v.toi))<=Fraction(ref.lo)
        quality.loc[i,m]=bool(ok)
assert quality[0].all()
out=[]
for subset,selector in [('all',np.ones(len(t1),bool)),('test',q.loc[t1.index,'part'].eq('test').values),('test-hard',((q.part=='test') & q.hard).loc[t1.index].values)]:
    for label,indices in [('pooled',t1.index[selector]),*[(s,t1.index[selector & (q.loc[t1.index,'scene'].values==s)]) for s in q.scene.unique()]]:
        if not len(indices):continue
        for family,modes in [('portfolio',[0,3,5]),('first_axis',[0,20,21,22])]:
            for guard in [False,True]:
                a=t1.loc[indices,modes]; b=t2.loc[indices,modes]; mask=quality.loc[indices,modes]
                selection=a.where(mask if guard else True*np.ones(a.shape,bool),np.inf).values.argmin(axis=1)
                v=b.values[np.arange(len(b)),selection].sum();ideal=b.where(mask if guard else True*np.ones(b.shape,bool),np.inf).min(axis=1).sum()
                best=b.sum().min();out.append([subset,label,family,guard,len(indices),b[0].sum(),best,v,ideal,*(np.bincount(selection,minlength=4)[:4])])
pd.DataFrame(out,columns='subset scene family quality n default_ns best_fixed_ns separated_round_ns same_round_min_ns choice0 choice1 choice2 choice3'.split()).to_csv(R/'oracle-summary.csv',index=False)
t=pd.read_csv(R/'tape-times.csv');t=t[t['round']>0];t['per_panel']=t.ns/t.loops
print(pd.read_csv(R/'oracle-summary.csv').query("subset=='test' and scene=='pooled'").to_string(index=False))
