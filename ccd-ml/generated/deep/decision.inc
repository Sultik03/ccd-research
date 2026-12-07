using namespace study;
const int base_axis=split_index;
if(policy<=smear)
    split_index=ranked_axis(base_axis,widths,tolerances,corners,policy);
else if(policy==explicit_look || policy==analytic || policy==10 || (policy==13 && ml::slot<ml::entries && ml::tick==ml::sampled[ml::slot]) || (policy==14 && ml::event<ml::gate)) {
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
    if(policy==13 || policy==14){
        auto& s=ml::states[ml::event];
        s.w=widths;s.t=tolerances;s.c=corners;
        s.f=ml::features(widths,tolerances,corners,ml::event,10);
        s.mask=ml::eligible(widths,tolerances);s.base=base_axis;
        for(int a=0;a<3;a++)if(s.f[3+a]<.25)s.mask&=~(1<<a);
        ++ml::slot;
        s.smear=ranked_axis(base_axis,widths,tolerances,corners,smear);
        s.look=look(true,scores,true);s.teacher=look(false,scores,true);
        split_index=policy==14?ml::model.choose(s.f,s.mask,base_axis):base_axis;
        ++ml::event;
    }else{
        split_index=look(policy==analytic || policy==10,scores,compare);
        if(policy==10)ml::tape->push_back(static_cast<unsigned char>(split_index));
    }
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
else if(policy==11){
    if(ml::cursor>=ml::tape->size())throw std::runtime_error("short replay");
    split_index=(*ml::tape)[ml::cursor++];
    if(!(widths[split_index]>tolerances[split_index]))throw std::runtime_error("ineligible tape axis");
}else if(policy==8 || policy==12){
    int mask=ml::eligible(widths,tolerances);
    if(mask&(mask-1)){
        auto f=ml::features(widths,tolerances,corners,0,ml::model.n);
        for(int a=0;a<3;a++)if(f[3+a]<.25)mask&=~(1<<a);
        if((mask&(mask-1)) && policy==8){
            split_index=ml::model.choose(f,mask,base_axis);
            NOTE(++ml::opportunities;ml::deviations+=split_index!=base_axis);
        }else if(policy==12){asm volatile("" : : "g"(&f),"g"(mask) : "memory");}
    }
}else if(policy==9){
    if(ml::tick==ml::target && ml::forced>=0 && widths[ml::forced]>tolerances[ml::forced])split_index=ml::forced;
}
else if((policy==7 || policy==8 || policy==9 || policy==12 || policy==15) && ml::event<ml::gate){
    const int e=ml::event++;
    if(policy==9 || policy==15){
        if(e==ml::target && ml::forced>=0 && widths[ml::forced]>tolerances[ml::forced])split_index=ml::forced;
        else if(policy==15 && e<ml::target){
            const auto f=ml::features(widths,tolerances,corners,e,ml::model.n);
            split_index=ml::model.choose(f,ml::eligible(widths,tolerances),base_axis);
        }
    }else if(policy!=12){
        const int mask=ml::eligible(widths,tolerances);
        if(mask&(mask-1)){
            const auto f=ml::features(widths,tolerances,corners,e,policy==7?10:ml::model.n);
            if(policy==8)split_index=ml::model.choose(f,mask,base_axis);
            else for(int a=0;a<3;a++)if((mask&(1<<a)) && f[7+a]>f[7+split_index])split_index=a;
            NOTE(++ml::opportunities;ml::deviations+=split_index!=base_axis);
        }
    }
}
if(policy==13 || policy==9)++ml::tick;
NOTE(++stats.splits);
