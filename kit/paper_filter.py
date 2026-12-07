"""Sensitivity with explicit Eq. 5 filter passed through the public API."""
from pathlib import Path
import subprocess,os
K=Path(__file__).resolve().parent;D=Path('derived');R=K/'results'
s=(K/'src/bench.cpp').read_text()
s=s.replace('Result r;','''Result r;
    ticcd::Array3 peak=ticcd::Array3::Ones();
    for(auto& pt:v)peak=peak.max(pt.array().abs());
    ticcd::Array3 filter=6.661338147750939e-15*peak.cube();''')
s=s.replace('ticcd::Array3::Constant(-1),0,r.toi','filter,0,r.toi')
p=D/'paper_driver.cpp';p.write_text(s)
args=['g++','-std=c++17','-O3','-DNDEBUG','-mavx2','-I'+str(K/'src'),'-ITight-Inclusion/src','-Ieigen-3.4.0','-DCOUNT',str(p),'build-count/ti/libtight_inclusion.a','build-count/spdlog/libspdlog.a','-pthread','-o','paper-driver']
subprocess.run(args,check=True)
for mode in ['base','look','time2','space2']:
    with (R/f'paper_{mode}.csv').open('w') as out:
        subprocess.run(['./paper-driver',D/'coords.bin',D/'all.ids',mode,'detail'],stdout=out,check=True)
