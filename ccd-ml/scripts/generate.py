from pathlib import Path
p=Path(__file__).resolve().parents[1]; old=p.parent/'ccd-p2'
src=(old/'build/lib/src/tight_inclusion/interval_root_finder.cpp').read_text().replace('#include "policies.hpp"','#include "learning.hpp"')
(p/'build/finder.cpp').write_text(src)
code=(old/'src/decision.inc').read_text()
code=code.replace('else if(policy==explicit_look || policy==analytic)', 'else if(policy==explicit_look || policy==analytic || policy==10 || (policy==13 && ml::event<ml::gate) || (policy==14 && ml::event<ml::gate))')
code=code.replace('split_index=look(policy==analytic,scores,compare);','''if(policy==13 || policy==14){
        auto& s=ml::states[ml::event];
        s.w=widths;s.t=tolerances;s.c=corners;
        s.f=ml::features(widths,tolerances,corners,ml::event,10);
        s.mask=ml::eligible(widths,tolerances);s.base=base_axis;
        s.smear=ranked_axis(base_axis,widths,tolerances,corners,smear);
        s.look=look(true,scores,true);s.teacher=look(false,scores,true);
        split_index=policy==14?ml::model.choose(s.f,s.mask,base_axis):base_axis;
        ++ml::event;
    }else{
        split_index=look(policy==analytic || policy==10,scores,compare);
        if(policy==10)ml::tape->push_back(static_cast<unsigned char>(split_index));
    }''')
code=code.replace('NOTE(++stats.splits);','''else if(policy==11){
    if(ml::cursor>=ml::tape->size())throw std::runtime_error("short replay");
    split_index=(*ml::tape)[ml::cursor++];
    if(!(widths[split_index]>tolerances[split_index]))throw std::runtime_error("ineligible tape axis");
}else if((policy==7 || policy==8 || policy==9 || policy==12 || policy==15) && ml::event<ml::gate){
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
NOTE(++stats.splits);''')
(p/'build/decision.inc').write_text(code)
