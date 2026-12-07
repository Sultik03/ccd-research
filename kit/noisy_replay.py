"""Exploratory, imperfect imitation. Teacher is recomputed on the visited path."""
from pathlib import Path
import subprocess,os
K=Path(__file__).resolve().parent
p=Path('noisy-project');src=p/'src';src.mkdir(exist_ok=True,parents=True)
for name in ['bench.cpp','replay.hpp','experiment.hpp','branch.inc','bound.inc']:
    (src/name).write_bytes((K/'src'/name).read_bytes())
h=src/'replay.hpp';h.write_text(h.read_text()+'''
#include <random>
namespace expccd {inline unsigned trust=100; inline std::mt19937 draw;}
''')
r=(K/'src/replay.cpp').read_text().replace('if(argc!=4)return 2;', 'if(argc!=5)return 2; expccd::trust=std::stoul(argv[4]);').replace('expccd::trace=&traces[i];','expccd::trace=&traces[i]; expccd::draw.seed(60121+i);')
(src/'replay.cpp').write_text(r)
import shutil
ti=Path('noisy-src');shutil.copytree('replay-src',ti,dirs_exist_ok=True)
f=ti/'src/tight_inclusion/interval_root_finder.cpp';s=f.read_text()
s=s.replace('else expccd::trace->push_back(static_cast<unsigned char>(split_index));','''else {
                    if(split_index!=original && std::uniform_int_distribution<unsigned>(0,99)(expccd::draw)>=expccd::trust)
                        split_index=original;
                    expccd::trace->push_back(static_cast<unsigned char>(split_index));
                }''')
f.write_text(s)
(p/'CMakeLists.txt').write_text((K/'CMakeLists.txt').read_text().replace('src/bench.cpp','src/replay.cpp'))
cm=os.environ.get('CMAKE_BIN','cmake')
subprocess.run([cm,'-S',str(p),'-B','build-noisy','-DCMAKE_BUILD_TYPE=Release','-DEXPERIMENT=REPLAY','-DTI_SRC='+str(ti.resolve()),'-DEIGEN_SRC='+str(Path('eigen-3.4.0').resolve()),'-DSPDLOG_SRC='+str(Path('spdlog').resolve())],check=True)
subprocess.run([cm,'--build','build-noisy','-j2','--target','bench'],check=True)
for trust in [25,50,75]:
    subprocess.run(['taskset','-c',str(min(os.sched_getaffinity(0))),'build-noisy/bench','derived/coords.bin','derived/heldhard.ids',K/'results'/f'replay_noise{trust}.csv',str(trust)],check=True)
