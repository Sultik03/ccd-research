from pathlib import Path
p=Path(__file__).resolve().parents[1];b=p/'build/meta';b.mkdir(exist_ok=True)
(b/'finder.cpp').write_text((p/'build/finder.cpp').read_text())
s=(p/'build/decision.inc').read_text().replace('using namespace study;', '''using namespace study;
const int requested=study::policy;
int policy=requested;
if(requested==8){
    policy=6;
    if(ml::event<ml::gate){
        const int index=ml::event++;
        const int mask=ml::eligible(widths,tolerances);
        if(mask&(mask-1)){
            const auto f=ml::features(widths,tolerances,corners,index,ml::model.n);
            const int choice=ml::model.choose(f,7,0);
            policy=choice==0?6:choice==1?3:5;
            NOTE(++ml::opportunities);
        }
    }
}''')
s=s.replace('NOTE(++stats.splits);','NOTE(if(requested==8)ml::deviations+=split_index!=base_axis; ++stats.splits);')
(b/'decision.inc').write_text(s)
