"""Cost-sensitive action regression, shallow tree imitation and one train-only aggregation round."""
from common import *
import time,json
from sklearn.linear_model import Ridge
from sklearn.tree import DecisionTreeRegressor
def fit(df,family,n,kind,name,thresholds,destination=M):
    start=time.perf_counter()
    x=df[[f'f{i}' for i in range(n)]].to_numpy()
    cost=df[[f'cost{i}' for i in range(3)]].to_numpy();valid=cost>0
    mincost=np.where(valid,cost,np.inf).min(axis=1)
    y=np.where(valid,np.minimum(4,np.log(np.maximum(cost,1)/mincost[:,None])),4)
    if kind=='imitation':y=(np.arange(3)[None,:]!=df.teacher.to_numpy()[:,None]).astype(float)
    base=cost[np.arange(len(cost)),df.base]
    weight=np.minimum(np.sqrt(base),np.quantile(np.sqrt(base),.95))
    for group in df.row.map(q.scene).unique():
        mask=(df.row.map(q.scene)==group).to_numpy();weight[mask]/=weight[mask].sum()
    weight*=len(weight)/sum(weight)
    m=Ridge(alpha=1.) if family=='linear' else DecisionTreeRegressor(max_depth=3,min_samples_leaf=32,random_state=60316)
    m.fit(x,y,sample_weight=weight)
    for thresh in thresholds:
        output=destination/(name+('-gate' if thresh else '')+'.model')
        with output.open('w') as out:
            size=0 if family=='linear' else m.tree_.node_count
            print(int(family!='linear'),n,thresh,size,file=out)
            if family=='linear':
                for a in range(3):print(m.intercept_[a],*m.coef_[a],file=out)
            else:
                t=m.tree_
                for i in range(t.node_count):
                    print(t.feature[i],t.threshold[i],t.children_left[i],t.children_right[i],*t.value[i,:,0],file=out)
    return dict(name=name,family=family,features=n,data=kind,states=len(df),seconds=time.perf_counter()-start)
if __name__=='__main__':
    train=pd.read_csv(R/'states-train.csv.gz',float_precision='round_trip')
    assert q.loc[train.row,'part'].eq('train').all()
    logs=[]
    for family in ('linear','tree'):
        for n in [7,10]:
            logs.append(fit(train,family,n,'cost',f'{family}-{n}',[0,.03]))
    logs.append(fit(train,'tree',10,'imitation','imitation',[0]))
    panel=ids('dagger-train',q[(q.part=='train') & q.cost_sample])
    raw=native(panel,14,'aggregate',M/'tree-10.model','observe')
    agg=pd.read_csv(io.StringIO(raw),float_precision='round_trip');assert q.loc[agg.row,'part'].eq('train').all()
    agg.to_csv(R/'states-aggregate-train.csv.gz',index=False)
    # Keep one copy of repeated feature-identical states that also have identical costs.
    union=pd.concat([train,agg],ignore_index=True).drop_duplicates(subset=['row','event','mask','base',*[f'f{i}' for i in range(10)],'cost0','cost1','cost2'])
    logs.append(fit(union,'tree',10,'aggregated','tree-aggregate',[0,.03]))
    pd.DataFrame(logs).to_csv(R/'training.csv',index=False)
