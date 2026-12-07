"""Offline verification of the released snapshot. No network or native compiler needed."""
import csv,gzip,hashlib,json,struct
from fractions import Fraction
from pathlib import Path
import pandas as pd,numpy as np
R=Path('results');I=Path('inputs')
def main():
    q=pd.read_csv(I/'queries.csv').set_index('id');raw=(I/'xyz.bin').read_bytes();types=(I/'vf.bin').read_bytes()
    assert len(q)==10908 and len(raw)==192*len(q) and len(types)==len(q)
    with gzip.open(I/'source_rows.jsonl.gz','rt') as fp:
        for row in q.itertuples():
            block=json.loads(next(fp));assert len(block)==8
            if row.collection!='scalable':assert all(p[6]==row.truth for p in block)
            f=[Fraction(p[k],p[k+1]) for p in block for k in (0,2,4)]
            xyz=raw[row.Index*192:(row.Index+1)*192]
            assert list(map(Fraction,struct.unpack('<24d',xyz)))==f
            assert hashlib.sha256(xyz).hexdigest()==row.geo_sha256
            assert types[row.Index]==(row.type=='vf')
        assert fp.readline()==''
    for r in pd.read_csv('provenance/root-members.csv').itertuples():
        assert hashlib.sha256((I/'roots'/f'{r.id}.wxf').read_bytes()).hexdigest()==r.sha256
    d=pd.read_csv(R/'per_query.csv').set_index('id')
    assert np.array_equal(d.truth,q.truth)
    t=pd.read_csv(R/'timings.csv');assert t.groupby('id')['round'].nunique().eq(10).all()
    assert len(t)==10*(d.time_panel=='paired').sum()
    assert t.groupby('id')[['bfs_hit','dfs_hit','bfs_toi','dfs_toi']].nunique().max().max()==1
    h=pd.read_csv(R/'references.csv');assert len(h)==q.loc[q.collection=='scalable','truth'].sum()
    assert h.status.eq('ok').all()
    b=pd.read_csv(R/'full_batches.csv')
    assert set(b['group'])=={'all','older_simulation','heldout'}
    for (g,k),x in b.groupby(['group','method']):
        assert x['round'].nunique()==(3 if g=='all' else 9)
        assert x.hits.nunique()==1 and x.ns.gt(0).all()
    if Path('SHA256SUMS').exists():
        for line in Path('SHA256SUMS').read_text().splitlines():
            want,name=line.split('  ',1);assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==want,name
    print('Verified selected inputs, original labels, reference files, repeated timings, replay structure and available package digests.')
if __name__=='__main__':main()
