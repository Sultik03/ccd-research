using namespace study;
const int base_axis=split_index;
if(policy<=smear)
    split_index=ranked_axis(base_axis,widths,tolerances,corners,policy);
else if(policy==explicit_look || policy==analytic) {
    auto look=[&](bool estimated,std::array<int,3>& scores,bool exhaustive) {
        int best=3,choice=base_axis;
        for(int j=0;j<3;j++){
            const int d=(base_axis+j)%3;
            if(widths[d]<=tolerances[d])continue;
            int live=0;
            std::array<bool,2> predicted{};
            if(estimated)predicted=analytical_halves(corners,d,err);
            bool failed=split_and_push(current,d,[&](const Interval3& child){
                if(estimated){
                    int side=child[d].lower==current[d].lower?0:1;
                    live+=predicted[side];
                } else {
                    bool inside; Array3 range;
                    live+=origin_in_function_bounding_box_vector<is_vertex_face>(child,
                       a_t0,b_t0,c_t0,d_t0,a_t1,b_t1,c_t1,d_t1,err,inside,minimum_separation,&range);
                    NOTE(if(policy==explicit_look)++stats.probes);
                }
            },is_vertex_face,max_time);
            if(failed){NOTE(++stats.fallback);return base_axis;}
            scores[d]=live;
            if(live<best){best=live;choice=d;}
            if(!exhaustive && best==0)break;
        }
        return choice;
    };
    std::array<int,3> scores={-1,-1,-1};
#ifdef OBSERVE
    bool compare=policy==analytic;
#else
    bool compare=false;
#endif
    split_index=look(policy==analytic,scores,compare);
#ifdef OBSERVE
    if(compare){
        std::array<int,3> ref={-1,-1,-1};
        int teacher=look(false,ref,true);
        stats.disagree+=teacher!=split_index;
        stats.score_diff+=ref!=scores;
        stats.tied+=std::count(scores.begin(),scores.end(),scores[split_index])>1;
    }
#endif
}
NOTE(++stats.splits);
