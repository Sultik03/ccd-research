"""Generate a separate checkout copy from the pinned sources; guard each edit."""
from pathlib import Path
import shutil
K=Path(__file__).resolve().parent
P=Path('Tight-Inclusion')
out=Path('variant-src'); shutil.copytree(P,out,dirs_exist_ok=True,ignore=shutil.ignore_patterns('.git'))
f=out/'src/tight_inclusion/interval_root_finder.cpp'
s=f.read_text()
a,b=s.split('    // Based on narrowphase benchmark,',1)
def fix(old,new):
    global b
    assert b.count(old)==1,old
    b=b.replace(old,new)
fix('        long iteration_count = 0;', '''#ifdef COUNT
        long pending=0;
#endif
        long iteration_count = 0;''')
fix('            ++iteration_count;', '''#ifdef COUNT
            if(iteration_count>0) --pending;
            auto& st=expccd::stats;
            st.queue=std::max(st.queue,pending+1);
            ++st.nodes;
            long depth=0;
            for(auto& r:current) depth+=std::max(r.lower.denom_power,r.upper.denom_power);
            st.depth=std::max(st.depth,depth);
#endif
            ++iteration_count;''')
fix('            if (!origin_in_bbox)', '#ifdef COUNT\n#include "bound.inc"\n#endif\n            if (!origin_in_bbox)')
fix('            int split_index = find_next_split(widths, tolerances);','''            int split_index = find_next_split(widths, tolerances);
#include "branch.inc"''')
fix('auto push = [&stacks](const Interval3 &child) {','''auto push = [&](const Interval3 &child) {
#ifdef COUNT
                ++pending;
#endif''')
fix('if (max_iterations > 0 && iteration_count > max_iterations) {','''if (max_iterations > 0 && iteration_count > max_iterations) {
#ifdef COUNT
                ++st.cap;
#endif''')
fix('current, split_index, push, is_vertex_face, max_time)) {','''current, split_index, push, is_vertex_face, max_time)) {
#ifdef COUNT
                ++st.overflow;
#endif''')
f.write_text('#include "experiment.hpp"\n'+a+'    // Based on narrowphase benchmark,'+b)
