"""Build an isolated replay binary. Primary experiment binaries are left untouched."""
import os,shutil,subprocess
from pathlib import Path
K=Path(__file__).resolve().parent
p=Path('replay-src');shutil.copytree('variant-src',p,dirs_exist_ok=True)
src=p/'src/tight_inclusion/interval_root_finder.cpp'
s=src.read_text().replace('#include "experiment.hpp"','#include "experiment.hpp"\n#include "replay.hpp"')
s=s.replace('#include "branch.inc"','''#include "branch.inc"
            if (expccd::trace) {
                if (expccd::playback) split_index=expccd::trace->at(expccd::cursor++);
                else expccd::trace->push_back(static_cast<unsigned char>(split_index));
            }''')
src.write_text(s)
project=Path('replay-project');project.mkdir(exist_ok=True)
if not (project/'src').exists():(project/'src').symlink_to(K/'src')
(project/'CMakeLists.txt').write_text((K/'CMakeLists.txt').read_text().replace('src/bench.cpp','src/replay.cpp'))
cmake=os.environ.get('CMAKE_BIN','cmake')
subprocess.run([cmake,'-S',str(project),'-B','build-replay','-DCMAKE_BUILD_TYPE=Release','-DEXPERIMENT=REPLAY','-DTI_SRC='+str(p.resolve()),'-DEIGEN_SRC='+str(Path('eigen-3.4.0').resolve()),'-DSPDLOG_SRC='+str(Path('spdlog').resolve())],check=True)
subprocess.run([cmake,'--build','build-replay','-j1','--target','bench'],check=True)
