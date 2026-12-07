from pathlib import Path
import csv,random,subprocess,time,sys,os
K=Path(__file__).resolve().parent;R=K/'results';D=Path('derived')
rows=list(csv.DictReader((R/'queries.csv').open()))
hold={'cloth-ball','rod-twist','puffer-ball'}
cpu=min(os.sched_getaffinity(0))
def index(name,vals): 
    p=D/(name+'.ids');p.write_text(''.join(f'{v}\n' for v in vals));return p
def call(build,mode,ids,kind,cap=1000000,**kwargs):
    return subprocess.run(['taskset','-c',str(cpu),f'build-{build}/bench',D/'coords.bin',ids,mode,kind,str(cap)],check=True,**kwargs)
def detail():
    allidx=index('all',range(len(rows)))
    for build,mode in [('original','base'),('count','base'),('original','bfs')]+[('count',m) for m in ['rt','ru','rv','time2','space2','look','bound']]:
        print(build,mode,flush=True)
        with (R/f'{build}_{mode}.csv').open('w') as f: call(build,mode,allidx,'detail',stdout=f)
    # Isolate cap behavior, without using reduced caps to score headroom.
    subset=index('cap',list(range(0,len(rows),31)))
    for mode in ['base','time2','space2','look']:
        with (R/f'cap8_{mode}.csv').open('w') as f:call('count',mode,subset,'detail',8,stdout=f)

def timing():
    nodes={int(r['row']):int(r['nodes']) for r in csv.DictReader((R/'count_base.csv').open())}
    main=[i for i,r in enumerate(rows) if r['group']=='main']
    hard=[i for i in main if nodes[i]>=128 and rows[i]['scene'] in hold]
    jobs=[('original','base'),('original','bfs')]+[('policy',m) for m in ['base','time2','space2','look','shadow']]
    rng=random.Random(88013)
    with (R/'batches.csv').open('w') as out:
        w=csv.writer(out);w.writerow(['round','group','build','mode','queries','ns','hits','sum_toi'])
        for rep in range(8):
            # Rep 0 warms entire workloads and is excluded from all summaries.
            todo=[]
            for label,seq in [('main',main),('heldhard',hard)]:
                seq=seq.copy();rng.shuffle(seq);path=index(label,seq)
                todo.extend((label,len(seq),path,build,mode) for build,mode in jobs)
            rng.shuffle(todo)
            for group,n,path,build,mode in todo:
                ans=call(build,mode,path,'batch',capture_output=True,text=True).stdout.strip().split(',')
                assert len(ans)==3
                w.writerow([rep,group,build,mode,n,*ans]);out.flush()
            print('timing round',rep,flush=True)
if __name__=='__main__':
    if sys.argv[1]=='detail':detail()
    else:timing()
