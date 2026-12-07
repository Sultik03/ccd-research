"""Once-per-query clairvoyant choice between three cheap ongoing split rules."""
import csv,os,random,subprocess
from pathlib import Path
import numpy as np,pandas as pd
K=Path(__file__).resolve().parent;D=Path('derived');R=K/'results'
read=lambda name:pd.read_csv(R/(name+'.csv'),float_precision='round_trip')
q=read('queries');names=['base','time2','space2'];a=[read('count_'+name) for name in names];b=a[0]
quality=np.vstack([np.where((z.hit==b.hit)&(z.tol==b.tol),z.nodes,1e15) for z in a])
exact=np.vstack([np.where((z.hit==b.hit)&(z.toi==b.toi)&(z.tol==b.tol),z.nodes,1e15) for z in a])
choice=quality.argmin(axis=0)
pd.DataFrame({'row':np.arange(len(q)),'policy':[names[i] for i in choice],'min_tests_same_boolean':quality.min(axis=0).astype(int),'min_tests_same_outputs':exact.min(axis=0).astype(int)}).to_csv(R/'portfolio_actions.csv',index=False)
(D/'oracle.dat').write_bytes(choice.astype('uint8').tobytes())
s=(K/'src/bench.cpp').read_text()
s=s.replace('auto start=Clock::now();','''std::ifstream f("derived/oracle.dat",std::ios::binary);
    std::vector<unsigned char> actions((std::istreambuf_iterator<char>(f)),{});
    if(actions.size()!=inputs.size())return 7;
    bool apply=std::getenv("ORACLE")!=nullptr;
    Policy available[]={Policy::base,Policy::time2,Policy::space2};
    auto start=Clock::now();''').replace('if(batch) results[k]','expccd::policy=available[apply?actions[idx[k]]:0];\n        if(batch) results[k]')
(D/'portfolio.cpp').write_text(s)
subprocess.run(['g++','-std=c++17','-O3','-DNDEBUG','-mavx2','-I'+str(K/'src'),'-ITight-Inclusion/src','-Ieigen-3.4.0',D/'portfolio.cpp','build-policy/ti/libtight_inclusion.a','build-policy/spdlog/libspdlog.a','-pthread','-o','portfolio'],check=True)
rng=random.Random(14013); hard=(b.nodes>=128)&q.scene.isin(['puffer-ball','cloth-ball','rod-twist']);main=q.group=='main'
with (R/'portfolio_times.csv').open('w') as out:
    w=csv.writer(out);w.writerow(['round','group','oracle','queries','ns','hits','sum_toi'])
    for rep in range(8):
        jobs=[]
        for group,sel in [('main',main),('heldhard',main&hard)]:
            order=list(np.where(sel)[0]);rng.shuffle(order)
            ids=D/(group+'-portfolio.ids');ids.write_text(''.join(f'{i}\n' for i in order))
            for flag in [0,1]:jobs.append((group,ids,flag,len(order)))
        rng.shuffle(jobs)
        for group,ids,flag,n in jobs:
            env=dict(os.environ);env.pop('ORACLE',None)
            if flag:env['ORACLE']='1'
            res=subprocess.check_output(['taskset','-c',str(min(os.sched_getaffinity(0))),'./portfolio',D/'coords.bin',ids,'base','batch'],env=env,text=True).strip().split(',')
            assert int(res[1])==n # all primary baseline candidates
            w.writerow([rep,group,flag,n,*res]);out.flush()
