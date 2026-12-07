"""Add an optional corner output and ranking hook to a build copy of the pinned source only."""
from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text()
def edit(a,b):
    global s
    assert s.count(a)==1,(a,s.count(a))
    s=s.replace(a,b)
edit('#include <map>','#include <map>\n#include "policies.hpp"')
for name in ['evaluate_bbox_one_dimension_vector','origin_in_function_bounding_box_vector']:
    edit('template <bool is_vertex_face>\n    bool '+name,'template <bool is_vertex_face, bool cache=false>\n    bool '+name)
edit('Scalar *tol = nullptr)','Scalar *tol = nullptr, study::Corners *saved=nullptr)')
edit('Scalar minv, maxv;', 'if constexpr (cache) (*saved)[dim]=vs;\n        Scalar minv, maxv;')
edit('Array3 *tolerance = nullptr)','Array3 *tolerance = nullptr, study::Corners *saved=nullptr)')
edit('if (!evaluate_bbox_one_dimension_vector<is_vertex_face>(', 'if (!evaluate_bbox_one_dimension_vector<is_vertex_face,cache>(')
edit('eps[i], box_in[i], ms, tol))','eps[i], box_in[i], ms, tol, saved))')
a=s.index('    bool interval_root_finder_bucket_DFS(');b=s.index('    void print_times()',a)
pre,post=s[:a],s[b:];s=s[a:b]
edit('++iteration_count;', '''++iteration_count;
            NOTE(++study::stats.tests);
            NOTE(for(const auto& ax:current) study::stats.depth=std::max<long>(study::stats.depth,std::max(ax.lower.denom_power,ax.upper.denom_power)));
            study::Corners corners;''')
edit('origin_in_function_bounding_box_vector<is_vertex_face>(', 'origin_in_function_bounding_box_vector<is_vertex_face,true>(')
edit('&true_tolerance);','&true_tolerance,&corners);')
edit('if (max_iterations > 0 && iteration_count > max_iterations) {','if (max_iterations > 0 && iteration_count > max_iterations) {\n                NOTE(++study::stats.cap);')
edit('int split_index = find_next_split(widths, tolerances);','int split_index = find_next_split(widths, tolerances);\n            #include "decision.inc"')
edit('if (split_and_push(\n                    current, split_index, push, is_vertex_face, max_time)) {','if (split_and_push(\n                    current, split_index, push, is_vertex_face, max_time)) {\n                NOTE(++study::stats.overflow);')
p.write_text(pre+s+post)
