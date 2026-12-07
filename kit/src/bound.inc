// Relax search order. Frontier boxes may return either outcome in one test.
// For YES, charge only the cheapest successful child. For NO, charge all
// children. The induction gives separate lower bounds on main predicate calls.
if(expccd::policy==expccd::Policy::bound && iteration_count==1) {
    constexpr int impossible=10000000;
    using Costs=std::pair<int,int>; // no, yes
    auto solve=[&](auto&& self,const Interval3& box,int depth)->Costs {
        if(depth==5) return {1,1};
        bool inside; Array3 range;
        bool live=origin_in_function_bounding_box_vector<is_vertex_face>(box,
            a_t0,b_t0,c_t0,d_t0,a_t1,b_t1,c_t1,d_t1,err,inside,minimum_separation,&range);
        if(!live) return {1,impossible};
        auto w=ticcd::width(box);
        if(inside || (w<=tolerances).all() || (range<=co_domain_tolerance).all())
            return {impossible,1};
        Costs best{impossible,impossible};
        for(int d=0;d<3;++d) {
            if(w[d]<=tolerances[d]) continue;
            int total=1, first=impossible;
            bool overflow=split_and_push(box,d,[&](const Interval3& child){
                auto c=self(self,child,depth+1);
                total=std::min(impossible,total+c.first);first=std::min(first,1+c.second);
            },is_vertex_face,max_time);
            if(overflow) first=1;
            best.first=std::min(best.first,total);best.second=std::min(best.second,first);
        }
        return best;
    };
    auto cost=solve(solve,current,0);
    expccd::stats.lower_no=cost.first;expccd::stats.lower_yes=cost.second;
}
