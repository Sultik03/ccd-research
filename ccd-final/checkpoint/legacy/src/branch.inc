// The current root policy can change only the first decision.
using expccd::Policy;
const int original=split_index;
auto policy=expccd::policy;
if (policy>=Policy::rt && policy<=Policy::rv && iteration_count==1) {
    const int d=int(policy)-int(Policy::rt);
    if (widths[d]>tolerances[d]) split_index=d;
} else if (policy==Policy::time2 || policy==Policy::space2) {
    Array3 score=widths/tolerances;
    if(policy==Policy::time2) score[0]*=2;
    else { score[1]*=2; score[2]*=2; }
    for(int d=0;d<3;++d) if(widths[d]>tolerances[d] && score[d]>score[split_index]) split_index=d;
} else if (policy==Policy::shadow) {
    expccd::sink=expccd::linear(widths/tolerances,true_tolerance);
} else if (policy==Policy::look) {
    int best=3;
    for (int k=0;k<3;++k) {
        const int d=(original+k)%3;
        if(widths[d]<=tolerances[d]) continue;
        int live=0;
        bool overflow=split_and_push(current,d,[&](const Interval3& child) {
            bool inside; Array3 range;
            live+=origin_in_function_bounding_box_vector<is_vertex_face>(child,
                a_t0,b_t0,c_t0,d_t0,a_t1,b_t1,c_t1,d_t1,err,inside,minimum_separation,&range);
#ifdef COUNT
            ++expccd::stats.probes;
#endif
        },is_vertex_face,max_time);
        if (!overflow && live<best) { best=live; split_index=d; }
        if (best==0) break;
    }
}
#ifdef COUNT
++expccd::stats.splits;
expccd::stats.changed+=(original!=split_index);
#endif
