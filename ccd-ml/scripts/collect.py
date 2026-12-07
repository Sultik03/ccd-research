from common import *
for name,z in q[q.cost_sample].groupby('part'):
    panel=ids('labels-'+name,z)
    raw=native(panel,13,'labels',binary='observe')
    a=pd.read_csv(io.StringIO(raw),float_precision='round_trip')
    assert (a.teacher==a.look).all()
    costs=a[['cost0','cost1','cost2']].values
    assert (costs[np.arange(len(a)),a.base]==a.row.map(q.tests)).all()
    a.to_csv(R/('states-'+name+'.csv.gz'),index=False)
    print(name,len(a),flush=True)
