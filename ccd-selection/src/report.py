"""Render the complete report from the distributed data tables."""
from pathlib import Path
import numpy as np,pandas as pd
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Paragraph
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from xml.sax.saxutils import escape
R=Path('results');q=pd.read_csv(R/'per_query.csv');s=pd.read_csv(R/'summary.csv').set_index('group')
full=pd.read_csv(R/'full_batches.csv');full['seconds']=full.ns/full.passes/1e9
batch=pd.read_csv(R/'batches.csv');over=pd.read_csv(R/'overheads.csv');ref=pd.read_csv(R/'toi_audit.csv')
cost=(over.ns/over.n).groupby(over.component).median()
src=pd.read_csv('provenance/sources.tsv',sep='\t').set_index('source')
for name,filename in [('S','DejaVuSans.ttf'),('B','DejaVuSans-Bold.ttf'),('T','DejaVuSerif.ttf')]:
    path=Path('/usr/share/fonts/truetype/dejavu')/filename
    if path.exists():pdfmetrics.registerFont(TTFont(name,str(path)))
def font(k):
    return k if k in pdfmetrics.getRegisteredFontNames() else {'S':'Helvetica','B':'Helvetica-Bold','T':'Times-Roman'}[k]
def H(x):return colors.HexColor(x)
class Doc:
    def __init__(self):
        self.c=canvas.Canvas('report.pdf',pagesize=(595.28,841.89));self.c.setTitle('Adaptive continuous collision detection · feasibility study');self.pg=0
    def page(self,section,title,lead=''):
        if self.pg:self.end()
        self.pg+=1;self.y=779;c=self.c
        c.setFillColor(H('#176362'));c.setFont(font('B'),9);c.drawString(44,808,section.upper())
        c.setStrokeColor(H('#a5c6c3'));c.line(44,795,551,795);self.p(title,22,'T',27,9)
        if lead:self.p(lead,10,'S',15,12,'#465e65')
    def p(self,txt,size=9.5,k='S',lead=14,gap=8,color='#22353b'):
        st=ParagraphStyle('x',fontName=font(k),fontSize=size,leading=lead,textColor=H(color))
        p=Paragraph(txt,st);_,hh=p.wrap(507,800);self.y-=hh;p.drawOn(self.c,44,self.y);self.y-=gap
    def h(self,txt):self.p(txt,12,'B',16,4,'#176362')
    def table(self,heads,rows,width):
        assert sum(width)==507
        for i,row in enumerate([heads,*rows]):
            cells=[]
            for val,w in zip(row,width):
                p=Paragraph(escape(str(val)),ParagraphStyle('t',fontName=font('S' if i else 'B'),fontSize=8.1,leading=11,textColor=H('#1d3034' if i else '#ffffff')))
                hh=p.wrap(w-10,500)[1];cells.append((p,hh))
            ht=max(hh for p,hh in cells)+8
            self.c.setFillColor(H(('#f0f5f4' if i%2 else '#ffffff') if i else '#28575c'));self.c.rect(44,self.y-ht,507,ht,stroke=0,fill=1)
            x=44
            for (p,hh),w in zip(cells,width):p.drawOn(self.c,x+5,self.y-hh-4);x+=w
            self.y-=ht
        self.y-=9
    def fig(self,name,height):
        im=ImageReader(str(Path('figures')/(name+'.png')));w,h=im.getSize();f=min(507/w,height/h);self.y-=f*h;self.c.drawImage(im,44+(507-f*w)/2,self.y,w*f,h*f);self.y-=5
    def sources(self,names):
        self.p('Sources  ·  '+'   /   '.join('<link href="'+src.loc[n,'url']+'" color="#176362"><u>'+n+'</u></link>' for n in names),7.7,'S',11,4)
    def end(self):
        if self.y<39:raise RuntimeError((self.pg,self.y))
        self.c.setStrokeColor(H('#bacfcd'));self.c.line(44,36,551,36)
        self.c.setFont(font('S'),8);self.c.setFillColor(H('#536770'));self.c.drawString(44,21,'CCD STRATEGY SELECTION   /   REPRODUCIBLE FEASIBILITY STUDY');self.c.drawRightString(551,21,str(self.pg));self.c.showPage()
    def finish(self):self.end();self.c.save()
def median(g,m):
    return full.loc[(full.group==g)&(full.method==m),'seconds'].median()
def sf(v,n=2):return f'{v:,.{n}f}'
def page1(d):
    d.page('Research decision','Geometry changes the winner. The evidence does not justify training.','NO-GO for an ML selector between the two pinned implementations. There is a reproducible strategy-selection opportunity for two slow edge–edge queries. A cheap deterministic rule captures it, and the four held-out scenes provide too little additional opportunity.')
    d.table(['Population','Queries','Best fixed DFS','Raw timing oracle','Saving'],[
        [name,f'{int(s.loc[k,"n"]):,}',sf(s.loc[k,'dfs_s'],3)+' s',sf(s.loc[k,'raw_oracle_s'],3)+' s',sf(s.loc[k,'gain_best_pct'],2)+'%']
        for k,name in [('all','Full mixed sample'),('excluding_two','Two outliers removed'),('heldout','Four held-out scenes')]],[155,70,95,105,82])
    d.p('The full-sample sum of measured per-query costs was 40.090 s for DFS and 17.838 s for the empirical oracle. The BFS lower bound was 104.588 s on that accounting, with four resource failures preventing a completed total. These values use each solver’s output as returned. A correctness-qualified oracle is considered separately on page 5.')
    d.fig('oracle_by_population',172)
    d.p('Figure 1. The estimated upper bound compares the per-query minimum with the best fixed traversal for the same displayed population. It charges no selection overhead and can favor noise on very short calls.',8,'S',11)
    a,b,c=[median('all',m) for m in ('dfs','oracle','angular')]
    d.p(f'In independent warmed full-batch replays, median times were {a:.2f} s for fixed DFS, {b:.2f} s for a lookup based on earlier timings, and {c:.2f} s for the post-hoc angular rule including its computation. The two exceptional queries both came from the same handcrafted cliff-edge scene. They account for more than 99% of the full per-query saving.')
    d.p('A correctness issue independently blocks unrestricted switching. The built-in numerical filter missed a known exactly representable contact with both traversals. Supplying the published filter recovered it. Legacy DFS still ignores several public parameters and uses a priority comparator that violates the C++ strict-weak-order requirement. Zero observed misses with the published filter do not establish a portable guarantee.',9.5,'B',14)
    d.sources(['Wang et al.','Public API','Root finder'])
def page2(d):
    d.page('Methods  /  conservative semantics','Which outputs can a selector promise?')
    d.p('Both methods search a parameter box in time and two primitive coordinates. For linearly moving endpoints, the point difference is multi-affine, so each component’s extrema over an axis-aligned box occur at its corners. A box can be discarded when a component’s entire conservatively widened range excludes zero. VF additionally prunes portions outside u + v ≤ 1. Subdivision and early stopping can return false positives; safe negative answers depend on valid interval and floating-point bounds.')
    d.table(['Property','Explicit BFS','Legacy DFS'],[
        ['Traversal and stopping','Priority by depth then time. Uses codomain size, parameter widths and containment tests.','Despite the name, uses a time-priority queue. Stops on containment or small parameter widths.'],
        ['Horizon and work cap','Reads t_max and max_itr. A positive cap can relax achieved tolerance.','Dispatcher returns directly. Ignores t_max, max_itr and zero-TOI refinement.'],
        ['Time and tolerance outputs','On normal success returns a lower time bound. Initializes and reports achieved tolerance.','On normal success returns a lower box-time endpoint. Leaves output_tolerance untouched.'],
        ['Exceptional termination','Overflow returns true. Optional queue-limit return is off in this build. A finite TOI is not established on every early-exit path.','Overflow also returns true without setting a finite TOI on that path. Comparator returns true for equal lower times.']],[106,201,200])
    d.p('The mathematical bisection argument requires positive tolerances for varying dimensions, retained children covering the domain, safe corner enclosures and representable dyadic arithmetic. For finite positive widths, normalized-width splitting reduces the unresolved dimensions under exact arithmetic. Finite unsigned dyadics, memory growth and Release builds with assertions disabled limit the implementation claim. The DFS comparator uses lower₁ ≥ lower₂, so comp(x,x) is true. C++ requires strict weak ordering. Timing it on libstdc++ is possible; portability of the claimed ordering is unestablished.')
    d.h('Settings and controls')
    d.p('Both get tolerance 10⁻⁶, zero minimum separation, t_max = 1, max_itr = −1 and no_zero_toi = false. With a known midpoint collision and horizon 0.25, BFS rejects and DFS reports the later contact. With an iteration cap of 2, BFS can return early at a larger achieved tolerance; DFS gives its uncapped result. Initial and endpoint contacts were exercised for both primitive types. Both recognized the endpoint controls, while the DFS source itself warns about t = 1. A distance tolerance does not specify an absolute time error.')
    d.p('The README calls BFS the recommended default. Both pinned public header declarations default to BUCKET_DEPTH_FIRST_SEARCH. Every call in this experiment supplies the enum explicitly. The unchanged library was built in Release mode with double inputs. Root-parity methods were outside the portfolio.')
    d.sources(['Public API','Dispatcher','Root finder','Dyadic representation','C++ priority queue'])
def page3(d):
    d.page('Evidence  /  data and measurement','A mixed panel with explicit provenance')
    rows=[]
    for k,title in [('simulation','2021 simulation sample'),('constructed','Handcrafted and unit tests'),('scalable','Six newer simulation frames')]:
        z=q[q.collection==k];rows.append([title,len(z),sum(z.type=='ee'),sum(z.type=='vf'),int(z.truth.sum())])
    d.table(['Source','Queries','Edge–edge','Vertex–face','True contacts'],rows+[['All',len(q),sum(q.type=='ee'),sum(q.type=='vf'),int(q.truth.sum())]],[160,79,88,88,92])
    d.p('The four older simulation scenes supplied 1,000 random cases per scene and primitive. Ten Erleben configurations and one unit-test collection supplied up to 64 per scene and primitive. Six sample frames from the later dataset supplied up to 128 per primitive. The selections were fixed before measurement. All 261,792 coordinates round-trip from the original fractions to binary64 exactly. There are 10,875 distinct typed geometries. The separate NYU handcrafted archive matched the geometry and label of all 1,280 selected Erleben records; 128 unit-test records came from the official sample repository.')
    d.p('Ground truth was read from eight consistent label entries per older query and aligned Boolean lists for newer frames. The 1,348 newer positives have WXF roots. Exact polynomial isolation or rational/radical enclosures yield their first reference time. A separate exact coplanarity and barycentric verifier checked 278 cases, including all older positives and the 21 timing outliers. It resolved 170 hits and 103 misses and left five identically coplanar cases unresolved. No published label was replaced.')
    d.h('Timing design')
    d.p('Inputs, labels, cached per-query error bounds and query order were prepared before the solver clock. Timings used native C++ steady_clock on a pinned logical CPU, double precision, GCC 14.2, CMake 3.31.6 and Eigen 3.4.0. The host exposed three AMD EPYC 9V74 virtual cores with a two-core CPU quota. Release flags included −O3, −DNDEBUG, −march=native, −mavx2 and explicit AVX-512 exclusions. Each timed process warmed both methods before recording. This is a cloud CPU measurement; laptop wall times remain unverified.')
    d.p('A 250 ms watchdog screened every call; unfinished calls were retried for 2 s. Both methods finished within this stage on 10,887 queries. Ten shuffled paired passes measured these cases with alternating method order. Five passes established rankings and five independent passes evaluated them. Seven native whole-panel replay rounds checked lookup throughput. The remaining 21 cases received longer and separately logged trials. Three warmed full-sample and nine held-out replay rounds tested the cheapest complete policies.')
    d.p('Sampling weights are deliberately heterogeneous. Only six of 8,000 older simulation queries are positive, whereas 1,348 of 1,500 newer sample queries are positive. The aggregate estimates performance for the specified mixture. It gives no estimate of contact prevalence or strategy frequencies in a production trajectory.')
    d.sources(['NYU collection','NYU handcrafted','2021 sample data','Scalable sample data'])
def page4(d):
    d.page('Results  /  mathematical accuracy','An error-filter choice changes the answer')
    d.p('For zero minimum separation, Eq. (5) requires εⱼ = k max(1, maxᵢ |xᵢⱼ|)³. The binary64 constants are 6.217248937900877 × 10⁻¹⁵ for EE and 6.661338147750939 × 10⁻¹⁵ for VF. The pinned automatic helper takes the componentwise minimum with 1. For the primary comparison we supplied the published filter using the unmodified public API. A scene-wide bound covering every coordinate would also envelop the per-query extrema. The formula and its implementation assumptions still matter for other precisions, scales or nonzero separation.')
    d.p('In the known dyadic control, s = 2⁻¹⁰ and d = 2⁻⁶⁵. The triangle is (s,0,0), (−d,0,0), (s,s,0). The point moves from (−d,0,−s) to (−d,0,s), exactly touching the second vertex at t = 1/2. Both automatic-filter calls returned false and infinite time. With Eq. (5), BFS returned true at 0.49951171875 and DFS returned true at 0.4998779296875. This independently replays a previously reported control. It is excluded from all sampled timings.')
    d.table(['Paper filter on source labels','Returned','False negatives','False positives','Unavailable'],[
        ['BFS',int(q.bfs_hit.notna().sum()),int(q.bfs_fn.sum()),int(q.bfs_fp.sum()),int(q.bfs_hit.isna().sum())],
        ['DFS',int(q.dfs_hit.notna().sum()),int(q.dfs_fn.sum()),int(q.dfs_fp.sum()),int(q.dfs_hit.isna().sum())]],[154,87,90,91,85])
    d.p('All four unavailable BFS outputs were labeled-positive unit-test EE queries. Each exceeded 2 seconds on the uncapped solver; a later process with a 2 GiB address-space limit failed to allocate. They have no Boolean or TOI. Among paired returns, 23 exact negatives were reported as hits by BFS alone, and 192 exact negatives by both. Conservative false positives can be compatible with an inclusion solver’s tolerance, while still affecting downstream work.')
    d.fig('time_of_impact',154)
    d.p('Figure 2. For the union of 1,487 independently time-checked positives, DFS returned 1,487 conservative times and BFS returned 1,484 with three unavailable. No measured returned time was later than its exact enclosure. One further unavailable BFS case and one completed positive have no exact time in this union. The maximum early offsets were 0.2483 and 0.2287 of a step for BFS and DFS, respectively. An early bound alone does not establish a practically accurate TOI.',8.4,'S',12)
    d.sources(['Wang et al.','Root finder','Scalable sample data'])
def page5(d):
    d.page('Results  /  runtime and admissibility','The expensive cases decide the aggregate')
    d.fig('runtime_distribution',177)
    d.p('Figure 3. Runtime of each traversal on identical queries. BFS quantiles cover completed calls. Four additional BFS calls exceeded two seconds and later hit a process memory limit. Both percentile curves use the primary median timings where available, with longer measured calls for the tail.',8.3,'S',12)
    d.table(['Strategy','Median call','95th percentile','99th percentile','Full cost estimate'],[
        ['BFS','0.411 µs','213.3 µs','2.95 ms','≥104.588 s'],
        ['DFS','0.371 µs','118.5 µs','0.586 ms','40.090 s'],
        ['Raw oracle','—','—','—','17.838 s']],[90,78,104,104,131])
    d.p('BFS was faster on 4,569 cases and DFS on 6,299, with 40 timing ties. At a greater-than-10% ratio, the counts were 3,988 and 5,737. The median ratio of slower time to faster time was 1.68×. Fast-call timing ranks were noisy: choosing the winner on the first five passes agreed with the later winner on 57.8% of the common panel. The largest reproducible reversals were several seconds, far above the clock noise.')
    d.p('The two cliff-edge positives were IDs 4022 and 4027. Independent polynomial checks confirmed contact. In the extended pass, BFS took about 8.8 and 8.3 seconds and DFS about 19.9 and 19.5 seconds. Exact values are in extended.csv. At the two-second preflight limit both appeared unfinished. The remaining initially censored BFS cases had fast DFS alternatives. Four BFS allocation failures remain explicitly censored; using their earlier two-second floors is already sufficient to identify DFS as the faster fixed choice.')
    d.h('Three interpretations of the oracle')
    d.p('For measured costs T, the unrestricted empirical oracle sums min(T_BFS,T_DFS). Requiring the chosen Boolean to match fixed DFS gives 17.837544 s across all 10,908, compared with 17.837508 s unrestricted. Requiring the published Boolean and a conservative time wherever verified covers 10,716 queries at 17.644194 s. Neither solver returned the exact Boolean on the other 192. This last value covers fewer inputs and cannot be subtracted from the full fixed total.')
    d.p('A deployment oracle minimizes only over mathematically admissible methods before seeing the answer. With the documented automatic filter, the exact control disqualifies both for a universal no-miss contract. For an API requiring achieved tolerance, a finite work budget or a shorter horizon, legacy DFS is ineligible. A BFS-only choice offers zero traversal-selection gain, conditional on BFS completing and meeting the requested contract. For uncapped closed-unit-interval Boolean plus TOI with Eq. (5), the portable two-method guarantee remains unestablished. The 55.5% raw saving is therefore a performance bound for this build, not a certified saving.')
def page6(d):
    d.page('Results  /  selection and generalization','A deterministic rule captures the observed benefit')
    d.p('The original feature set measures relative endpoint displacement, initial and swept AABB separation, primitive size, length ratio, coordinate magnitude and angular degeneracy. Initial box separation lower-bounds primitive distance. EE angle is between segment directions; VF angle is between the two triangle edges. These quantities require only original geometry.')
    d.table(['Native component, randomized full panel','Median per query'],[
        ['Seven-feature vector',sf(cost.features,2)+' ns'],
        ['Features plus a fixed branch decision',sf(cost.feature_and_decision,2)+' ns'],
        ['Branch decision on cached features',sf(cost.decision_cached,2)+' ns'],
        ['Primitive-type read and accumulation',sf(cost.read_type,2)+' ns'],
        ['Caller-supplied Eq. (5) filter computation',sf(cost.eq5_filter,2)+' ns']],[351,156])
    d.p('These are median results over 21 rounds, each with 32 passes. They include traversal of input arrays and checksum accumulation. The cached decision is an untrained several-comparison proxy, so trained-model inference remains unmeasured. The filter is common to both methods. On the held-out population the raw upper bound is about 87 ns per query, including timing noise. Charging 43 ns for feature extraction and dispatch leaves roughly 44 ns per query, or 0.14% of fixed time, even with perfect choice.')
    u=pd.read_csv(R/'timing_uncertainty.csv');h=u[(u.population=='heldout')&(u.method=='oracle')].iloc[0]
    d.table(['Warm batch, median','Fixed DFS','Timing lookup','Angular rule'],[
        [name,*[sf(median(k,m)*scale,prec)+unit for m in ('dfs','oracle','angular')]]
        for k,name,scale,prec,unit in [('all','Full sample · 3 repeats',1,2,' s'),('heldout','Four held-out scenes · 9',1000,2,' ms'),('older_simulation','Older simulations · 9',1000,2,' ms')]],[178,109,110,110])
    d.p(f'The full-panel timing lookup returned 1,698 hits versus 1,681 for fixed DFS and for the angular rule. Its 17 extra positives are explicit. Unlike a fair deployable model, the lookup saw earlier timing of each exact query. On cow-heads, mat-twist, puffer-ball and rod-twist, the paired median saving was {h.paired_median_saving_pct:.2f}% with a repetition-bootstrap interval of {h.bootstrap_low_pct:.1f}% to {h.bootstrap_high_pct:.1f}%. This interval describes timing variability conditional on these scenes. Median paired savings and ratios of marginal medians can differ.')
    d.p('Only 19 EE queries met the post-hoc near-parallel rule, including both expensive DFS cases. It selects BFS when both edges have nonzero length and their squared normalized cross product is at most binary64 machine epsilon. All other queries use DFS. Its three whole-panel runs include the angle calculation. The older predefined multi-feature rule took a median 1.993 s on the common panel versus 0.764 s for fixed DFS. The development-only primitive-type lookup took 0.768 s. Neither provided a consistent gain.')
    d.p('The post-hoc rule and the timing lookup are within the observed timing variation on this sample. The two geometries are distinct but share one source scene. Removing exact duplicates preserves a 55.51% apparent saving; omitting the entire cliff-edge scene reduces it to 6.23%. These data support a geometric explanation for particular outliers and provide insufficient evidence for an ML advantage across new scenes.')
def page7(d):
    d.page('Decision  /  reproducibility','What would justify reopening the ML study?')
    d.fig('geometry_and_winner',196)
    d.p('Figure 4. Values below 1 favor BFS. The two almost-parallel EE queries where DFS took about 20 seconds both favor BFS. Near-parallelism alone says little about most queries. Points for four unavailable BFS times use conservative lower bounds. Scene frequencies, roots and features are available per query for alternative workload weightings.',8.4,'S',12)
    d.h('Decision against the pre-experiment criteria')
    d.p('The full-sample oracle exceeded the chosen 10% performance gate. Four held-out scenes did not, even before selection cost. A simple rule matched the expensive-case benefit. The numerical filter and DFS contract also prevent a blanket correctness guarantee. Therefore stop before ML training. This decision concerns the two requested implementations and workload; it leaves open a different portfolio with a corrected contract and independently recurring slow regimes.')
    d.h('Conditions for a subsequent experiment')
    d.p('First establish a common conservative output contract, validated numerical bounds and a time ordering that satisfies C++ requirements. Include exact endpoint, zero-contact, overflow and resource-limit tests. Decide how applications handle an operation that cannot finish. Next collect distinct scenes or trajectories with independently recurring outliers and freeze their deployment weights. Recalculate the oracle, false-positive cost and conservative-TOI accuracy before learning.')
    d.p('Only if those conditions hold, compare a shallow cost-sensitive tree against the best fixed solver, a primitive-type rule, the deterministic angular rule and the measured oracle. Split whole scenes or trajectories before feature tuning, keep correlated frames and duplicate geometries within folds, and charge feature and inference time in the native application. Use elapsed simulation time and collision outcomes as endpoints.')
    d.h('Reproduction')
    d.p('Start with README.md and protocol.txt. Source versions and build flags are in provenance/. Exact inputs and WXF roots are in inputs/. results/per_query.csv links every measurement to a source file, index and label. The archive includes per-round timings, longer-run failure statuses, exact algebraic checks, geometry-band and scene tables, four vector figures and standalone scripts. Host timing and resource ceilings may change on reproduction.')
    d.sources(['CCD project','Public API','2021 sample data','Scalable dataset','Wang et al.'])
if __name__=='__main__':
    doc=Doc()
    for render in [page1,page2,page3,page4,page5,page6,page7]:render(doc)
    doc.finish()
