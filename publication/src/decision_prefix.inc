if(policy>=30){
    using namespace study;
    const int base0=base_axis;
    auto fast=[&]()->int{
        int best=3,choice=base0;
        for(int j=0;j<3;j++){
            const int d=(base0+j)%3;
            if(widths[d]<=tolerances[d])continue;
            const auto halves=current[d].bisect();
            if(halves.first.lower>=halves.first.upper||halves.second.lower>=halves.second.upper)return base0;
            bool p0=true,p1=true;
            if(d==0){if(max_time!=1){p1=halves.second.overlaps(0,max_time);p0=halves.first.overlaps(0,max_time);}}
            else if(is_vertex_face&&d==1){p1=NumCCD::is_sum_leq_1(halves.second.lower,current[2].lower);p0=NumCCD::is_sum_leq_1(halves.first.lower,current[2].lower);}
            else if(is_vertex_face&&d==2){p1=NumCCD::is_sum_leq_1(current[1].lower,halves.second.lower);p0=NumCCD::is_sum_leq_1(current[1].lower,halves.first.lower);}
            int live=0;
            if(p0||p1){const auto pr=analytical_halves(corners,d,err);live=int(p0&&pr[0])+int(p1&&pr[1]);}
            if(live<best){best=live;choice=d;}
            if(best==0)break;
        }
        return choice;
    };
    const int mask=ml::eligible(widths,tolerances);
    int teacher=-1;
    if(policy==30){split_index=fast();teacher=split_index;if(ml::tape)ml::tape->push_back((unsigned char)split_index);}
    else if(policy==31){ // perfect decisions from the tape plus the cost of features and tree inference
        if(ml::cursor>=ml::tape->size())throw std::runtime_error("short replay");
        split_index=(*ml::tape)[ml::cursor++];
        if(mask&(mask-1)){const auto f=fin::features(widths,tolerances,corners,err,fin::used);fin::sink+=fin::tree.choose(f,mask,base0);}
    }
    else if(policy==32){ // full-depth live tree
        if(mask&(mask-1)){const auto f=fin::features(widths,tolerances,corners,err,fin::used);split_index=fin::tree.choose(f,mask,base0);
            NOTE(++ml::opportunities;ml::deviations+=split_index!=base0);}
    }
    else if(policy==35){ // full-depth live tree, branchless layout (default rule for the first fin::warm splits)
        if((mask&(mask-1)) && fin::step>=fin::warm){const auto f=fin::features(widths,tolerances,corners,err,fin::used);split_index=fin::flat.choose(f,mask,base0);
            NOTE(++ml::opportunities;ml::deviations+=split_index!=base0);}
    }
    else if(policy==36){ // tape decisions plus branchless-tree overhead
        if(ml::cursor>=ml::tape->size())throw std::runtime_error("short replay");
        split_index=(*ml::tape)[ml::cursor++];
        if(mask&(mask-1)){const auto f=fin::features(widths,tolerances,corners,err,fin::used);fin::sink+=fin::flat.choose(f,mask,base0);}
    }
    else if(policy==37){ // feature extraction only (no inference), default decisions
        if(mask&(mask-1)){const auto f=fin::features(widths,tolerances,corners,err,fin::used);fin::sink+=long(f[fin::used-1]>0);}
    }
    else if(policy==33){ // closed-loop noisy teacher, tape recorded for later timed replay
        split_index=fast();teacher=split_index;
        if((mask&(mask-1)) && fin::uniform()<fin::noise){
            if(fin::noise_kind==0)split_index=base0;
            else {int k=__builtin_popcount(mask),pick=int(fin::uniform()*k);for(int a=0;a<3;a++)if(mask&(1<<a)){if(pick--==0){split_index=a;break;}}}
        }
        if(ml::tape)ml::tape->push_back((unsigned char)split_index);
    }
    if(fin::tracing && (mask&(mask-1))){
        if(teacher<0)teacher=fast();
        fin::trace.push_back({fin::row,fin::step,base0,mask,teacher,split_index,fin::features(widths,tolerances,corners,err,fin::nf)});
    }
    ++fin::step;
} else
