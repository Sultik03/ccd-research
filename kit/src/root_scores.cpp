// Build from the original TU to call the very same private inclusion predicate.
#include <tight_inclusion/interval_root_finder.cpp>
#include <tight_inclusion/ccd.hpp>
#include <iostream>
#include <fstream>
int main(int argc,char** argv){
    if(argc!=2)return 2;
    std::ifstream data(argv[1],std::ios::binary);
    std::array<double,24> raw;
    std::cout<<"row,root_live,eligible,base_axis,t,u,v,base_score,best_score\n";
    for(int i=0;data.read(reinterpret_cast<char*>(raw.data()),sizeof(raw));++i){
        using namespace ticcd;
        std::vector<Vector3> v(8);
        for(int j=0;j<8;++j)v[j]=Eigen::Map<Vector3>(raw.data()+3*j);
        auto tol=compute_vertex_face_tolerances(v[0],v[1],v[2],v[3],v[4],v[5],v[6],v[7]);
        Interval span(NumCCD(0,0),NumCCD(1,0));Interval3 root={span,span,span};
        auto err=get_numerical_error(v,true,false);
        auto test=[&](const Interval3& b, bool& inside, Array3& range){
            return origin_in_function_bounding_box_vector<true>(b,v[0],v[1],v[2],v[3],v[4],v[5],v[6],v[7],err,inside,0,&range);
        };
        Array3 range;bool inside;bool live=test(root,inside,range);
        Array3 widths=width(root);int base=find_next_split(widths,tol);
        bool eligible=live&&!inside&&!(widths<=tol).all()&&!(range<=1e-6).all();
        std::array<int,3> scores={-1,-1,-1};
        if(eligible)for(int d=0;d<3;++d)if(widths[d]>tol[d]){
            int retained=0;
            bool overflow=split_and_push(root,d,[&](const Interval3& b){
                bool contained;Array3 size;retained+=test(b,contained,size);
            },true,1);
            if(!overflow)scores[d]=2-retained;
        }
        std::cout<<i<<','<<live<<','<<eligible<<','<<base<<','<<scores[0]<<','<<scores[1]<<','<<scores[2]<<','
                 <<scores[base]<<','<<*std::max_element(scores.begin(),scores.end())<<'\n';
    }
}
