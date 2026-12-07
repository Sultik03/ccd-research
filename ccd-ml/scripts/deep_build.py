"""Generate an all-depth experiment in an isolated build directory, preserving the first experiment's objects."""
from pathlib import Path
import subprocess
P=Path(__file__).resolve().parents[1];b=P/'build/deep';b.mkdir(exist_ok=True)
def change(s,old,new):
    assert s.count(old)==1,old
    return s.replace(old,new)
header=(P/'src/learning.hpp').read_text()
header=change(header,'inline int event=0,target=-1,forced=-1;', '''inline int event=0,target=-1,forced=-1;
inline std::array<int,gate> sampled{};
inline int tick=0,slot=0,entries=0;
''')
header=change(header,'f[6]=index/7.;','f[6]=1.-w.maxCoeff();')
(b/'learning.hpp').write_text(header)
code=(P/'build/decision.inc').read_text()
code=change(code,'(policy==13 && ml::event<ml::gate)','(policy==13 && ml::slot<ml::entries && ml::tick==ml::sampled[ml::slot])')
code=change(code,'s.mask=ml::eligible(widths,tolerances);s.base=base_axis;','''s.mask=ml::eligible(widths,tolerances);s.base=base_axis;
        for(int a=0;a<3;a++)if(s.f[3+a]<.25)s.mask&=~(1<<a);
        ++ml::slot;''')
code=change(code,'else if((policy==7 ||', '''else if(policy==8 || policy==12){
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
else if((policy==7 ||''')
code=change(code,'NOTE(++stats.splits);','if(policy==13 || policy==9)++ml::tick;\nNOTE(++stats.splits);')
(b/'decision.inc').write_text(code)
(b/'finder.cpp').write_text((P/'build/finder.cpp').read_text())
src=(P/'src/experiment.cpp').read_text()
src=change(src,'ml::event=0;ml::cursor=0;', 'ml::event=0;ml::cursor=0;ml::slot=0;ml::tick=0;')
src=change(src,'void labels(int id,const Query& q,bool aggregate){','''void labels(int id,const Query& q,bool aggregate,int splits){
    std::mt19937 rng(50761u+static_cast<unsigned>(id));
    ml::entries=std::min(ml::gate,splits);
    for(int i=0;i<ml::entries;i++){
        int lo=i*splits/ml::entries, hi=(i+1)*splits/ml::entries-1;
        ml::sampled[i]=std::uniform_int_distribution<int>(lo,hi)(rng);
    }''')
src=change(src,'int n=ml::event;auto states=ml::states;', 'int n=ml::event;if(n!=ml::entries || ml::tick!=splits)throw std::runtime_error("trace length mismatch");auto states=ml::states;')
src=change(src,"<<id<<','<<e<<','<<s.base", "<<id<<','<<ml::sampled[e]<<','<<s.base")
src=change(src,'ml::target=e;ml::forced=a;', 'ml::target=ml::sampled[e];ml::forced=a;')
src=change(src,'action=="aggregate");return 0;', 'action=="aggregate",e.repeat);return 0;')
src=change(src,'for(auto& e:ids){run(queries.at(e.id),13);states.insert','''for(auto& e:ids){
            ml::entries=std::min(ml::gate,e.repeat);
            for(int i=0;i<ml::entries;i++)ml::sampled[i]=(2*i+1)*e.repeat/(2*ml::entries);
            run(queries.at(e.id),13);states.insert''')
src='#include <random>\n'+src
(b/'experiment.cpp').write_text(src)
