"""Render the standalone feasibility report. The tables use the archived measurements."""
from pathlib import Path
import json,os
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,PageBreak
from PIL import Image as PILImage
K=Path(__file__).resolve().parent;R=K/'results';F=K/'figures'
out=Path(os.environ.get('REPORT_PATH',str(K/'feasibility-report.pdf')))
for name,file in [('Regular','DejaVuSans.ttf'),('Bold','DejaVuSans-Bold.ttf'),('Mono','DejaVuSansMono.ttf')]:
    pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/dejavu/'+file))
pdfmetrics.registerFontFamily('Regular',normal='Regular',bold='Bold',italic='Regular',boldItalic='Bold')
ink='#193442';accent='#006963'; muted='#445e69';rule='#cad7d8';tint='#e7f2ef'
W=501;story=[]
def st(name,font,size,lead,color=ink,**kw):
    return ParagraphStyle(name,fontName=font,fontSize=size,leading=lead,textColor=colors.HexColor(color),**kw)
body=st('body','Regular',9.25,14.2,spaceAfter=6.8)
small=st('small','Regular',8.1,12,muted,spaceAfter=5)
title=st('title','Bold',25,29,spaceAfter=10)
sub=st('sub','Bold',12.5,16,accent,spaceBefore=6,spaceAfter=5)
kicker=st('section','Bold',8,11,accent,spaceAfter=6)
cell=st('cell','Regular',8.1,11.8)
headcell=st('headcell','Bold',8,11,'#ffffff')
def p(s,style=body):story.append(Paragraph(s,style))
def h(s):p(s,sub)
def page(section,heading):
    if story:story.append(PageBreak())
    p(section.upper(),kicker);p(heading,title)
def table(head,rows,widths=None):
    data=[[Paragraph(str(v),headcell if i==0 else cell) for v in row] for i,row in enumerate([head,*rows])]
    widths=widths or [W/len(head)]*len(head)
    t=Table(data,colWidths=widths,hAlign='LEFT',repeatRows=1)
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#234b58')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f2f6f5')]),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),4.2),('BOTTOMPADDING',(0,0),(-1,-1),4.2),('LINEBELOW',(0,-1),(-1,-1),.5,colors.HexColor(rule))]))
    story.extend([t,Spacer(1,8)])
def call(s):
    t=Table([[Paragraph(s,st('call','Regular',10.2,15.5))]],colWidths=[W])
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),colors.HexColor(tint)),('LINEBEFORE',(0,0),(0,-1),3,colors.HexColor(accent)),('LEFTPADDING',(0,0),(-1,-1),12),('RIGHTPADDING',(0,0),(-1,-1),12),('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),8)]))
    story.extend([t,Spacer(1,8)])
def fig(name,caption,w=460):
    im=F/(name+'.png');pi=PILImage.open(im);a,b=pi.size
    story.append(Image(str(im),width=w,height=w*b/a));p(caption,small)
def fmt(x):return f'{int(x):,}'
def ref(label,url):return f'<link href="{url}" color="{accent}">{label}</link>'
j=json.loads((R/'summary.json').read_text())
cc=pd.read_csv(R/'census_summary.csv');tm=pd.read_csv(R/'timing_summary.csv')
pin='6f84001a790a9d3362b7c13d410037140d83fa2c'
url='https://github.com/Continuous-Collision-Detection/Tight-Inclusion/blob/'+pin+'/src/tight_inclusion/'
page('Decision memo  /  3 December 2026','Should a learned policy choose<br/>Tight Inclusion subdivisions?')
call('<b>NO-GO for the complete research plan as proposed.</b> The automatic numerical filter misses a provable contact before the first split. The deployable subdivision rules tested here also miss the runtime target. There is measurable value in choosing better splits deeper in the tree.')
p('The decision concerns a CPU vertex–face solver with linear trajectories. The experiments measure how much work a better split can remove, what it costs to choose it, and whether the underlying verifier supports a conservative result.')
h('What changes the decision')
p('<b>A counterexample sets a hard limit on the claim.</b> A moving point reaches a stationary triangle vertex at exactly t = ½. The unmodified solver returns false with infinite TOI. Passing the filter specified in the paper through the same public API gives a conservative time of 0.49951171875. The sample-based checks alone would have missed this failure.')
p('<b>The first split offers little leverage.</b> Trying all legal root directions and picking the best completed run saves 0.193% of enclosure tests on the primary sample. Changing decisions throughout the tree with one-step lookahead removes 24.0% of main tests, before charging for 24.1 million child probes.')
p('<b>Perfect imitation has value.</b> On 5,778 predefined difficult queries from three held-out scenes, a recorded sequence of lookahead decisions saves 25.3% of wall time. Replaying that sequence while also computing a six-feature linear score saves 17.8%. A live policy would have to produce the decisions from current geometry.')
fig('runtime','Figure 1. Paired elapsed-time ratios. Points show medians across seven shuffled rounds and whiskers show the full repeat range. Each round uses the same query order for every method in its group.',450)
p('I would reopen the training decision for a verifier with a justified filter and an application workload in which these difficult queries account for substantial CPU time. The results justify testing a cheap discriminator in that setting. They do not establish a learned speedup or a priority claim.',small)

page('Evidence and sampling','What the archives actually contain')
p('I downloaded all six NYU query-bearing archives, totaling 2,320,971,212 compressed bytes. The audit matched every VF coordinate file to its Boolean file by scene and numeric frame. It checked eight vertices per query, six integer fields per vertex, nonzero denominators, JSON Boolean types and exact counts. Within each frame, the WXF query indices matched the true-label indices. The six public sample frames and their labels were byte-identical to their NYU counterparts.')
table(['NYU scene','VF queries','True','False','Frame files','Timed sample'],[[r.scene,fmt(r.queries),fmt(r.true),fmt(r.queries-r.true),fmt(r.frames),fmt(min(2048,r.queries))] for r in pd.read_csv(R/'archives.csv').itertuples()]+[['Total','1,052,610','1,027,687','24,923','2,891','11,041']],[116,82,80,64,75,84])
p('<b>The archive is conditioned on an earlier CCD decision.</b> Belgrod et al. describe testing broad-phase pairs with Wang et al.’s method and sending surviving candidates to Mathematica. Consequently, benchmark agreement cannot certify the earlier filter or estimate the prevalence of hard cases among all broad-phase pairs. The reference concerns modeled trajectories. '+ref('Dataset paper, §4','https://arxiv.org/pdf/2112.06300v5'))
h('Three populations were kept separate')
p('<b>Full census.</b> The instrumented default processed every NYU VF query. GMP reconstructed every input rational and verified exact binary64 round trips for all 25,262,640 coordinates. All 11,119 sampled NYU records reproduced the census work counts, Boolean results, TOIs and output tolerances exactly.')
p('<b>Primary comparisons.</b> Within each scene, query indices were sampled uniformly without replacement in numeric frame order, up to 2,048 per scene. All 801 cloth-funnel queries were included. A separate positive supplement added 78 distinct queries for TOI checks. The main sample contains 230 repeated binary coordinate records beyond the first occurrence, all within scenes. Throughput weights queries as they appear. Cloth-ball, puffer-ball and rod-twist were designated held out before the runs. No model was fitted.')
p('<b>Older collection.</b> The separate Sample-Queries repository has 103,085 VF queries across the downloaded files. I validated its seven-column format and all eight copies of each label. The stress sample used 168 records from Erleben and unit-test files. A follow-up drew 2,048 per scene from chain, cow-heads, golf-ball and mat-twist. The older repository is a sample of the original collection. The 2021 paper’s larger headline counts describe its full collection.')
p('Per-archive and per-frame SHA-256 digests, root-index audit, source query IDs and split assignments are in the package. NYU states that rights are reserved unless otherwise indicated. The package contains measurements, retrieval code and an MIT-licensed solver snapshot. The public sample-data repository has its own Apache-2.0 license.',small)

page('Baseline profile','Difficulty depends on the query stream')
table(['Full NYU census','Median tests','95th pct. tests','Maximum tests','Max. depth'],[[r['scene'],fmt(r.p50),fmt(round(r.p95)),fmt(r['max']),fmt(r.depth_max)] for _,r in cc.iterrows()],[132,91,102,100,76])
p('Across the census the baseline performed 601,698,751 enclosure tests and 319,472,247 bisections. Maximum depth is measured from the root at depth zero. Median maximum depth per query was 54, p95 was 57 and the largest pending frontier held 5,357 boxes. The hardest 1% used 14.0% of all tests. A total of 940,764 queries reached 128 tests and accounted for 99.0% of work. No census query triggered the cap or the overflow return.')
fig('workload','Figure 2. Fraction of queries requiring at least the indicated work. Logarithmic axes show both the mass of one-box queries in the older sample and the extreme right tail of the NYU census.',438)
p('On the primary 11,041-query sample, median single-call wall time was 65.7 μs and p95 was 419.6 μs. The 1.457 s median batched total includes the public CCD call and its per-query error filter. Per-call times come from a separate timestamped sweep and include timer noise. The breadth-first mode took 13.173 s in the same primary batch.')
p('In the older simulation sample, 6,614 of 8,192 queries finished at the root. The median was one test, p95 was seven, and all 16 difficult queries were from golf-ball. Those 16 used 21.7% of tests. The unmodified solver averaged 0.578 μs per query in repeated batches. Online lookahead took 1.40× baseline wall time. These workload differences prevent a single pooled speedup from describing deployment.',small)

page('Counterfactual experiment','How much work can a better split save?')
p('The baseline chooses the first maximum of width divided by its per-axis tolerance among axes whose width strictly exceeds tolerance. Indices are ordered t, u, v. The time tolerance uses the largest endpoint change in the residual at parameter corners. The spatial tolerances use corresponding edge variations. The code applies a factor of three and gives a constant direction infinite tolerance.')
table(['Policy','Main tests / baseline','Main time / baseline','Held-out hard time / baseline'],[
['Scaled-width default','1.000','1.000','1.000'],
['Double time score','1.257','1.303','1.372'],['Double both spatial scores','1.117','1.161','1.113'],
['One-step lookahead','0.760','2.586','2.593'],['Explicit BFS at pin','—','9.245','8.364']
],[156,108,110,127])
p('Time ratios are medians of paired ratios. The table’s lookahead test count includes only boxes processed by traversal. Lookahead performs 8,312,591 main tests and 24,067,353 additional probes. The baseline performs 10,933,691 tests. The greedy rule tries eligible axes, counts children that survive the original simplex and enclosure tests, and keeps the baseline axis on equal scores. It rechecks children during ordinary traversal. A caching implementation could alter its cost.')
h('How policy scope changes the estimate')
p('<b>Exact first-decision oracle.</b> For each query, force each legal root axis, then run the unchanged baseline to completion. Sum the minimum test counts per query. Even though 4,615 queries improve, the maximum aggregate saving in this policy class is 0.193% on the primary set and 0.187% on held-out difficult queries. Root-only runs agree on every sampled Boolean, TOI and output tolerance. This bounds test counts for this restricted policy class.')
p('<b>One decision for an entire query.</b> An oracle can instead select the cheapest complete run among the default, double-time and double-spatial rules. Requiring the same Boolean and tolerance gives 10.87% fewer primary tests and 11.78% fewer held-out hard tests. Requiring the identical TOI too reduces these figures to 4.47% and 4.84%. Table-driven dispatch using the Boolean-matching choices saved 9.51% and 8.57% wall time, respectively, before paying to predict the rule.')
p('<b>A realizable sequence of deeper choices.</b> Online lookahead removes 24.0% of primary traversal tests and 21.2% of held-out difficult tests. A frame-cluster bootstrap within each of the six fixed scenes gives a 95% interval of 22.7–25.2% for the primary work reduction. Weighting scene means by full-archive query counts gives 22.0%. These estimates concern work. Wall time includes generating the choices.')
p('<b>A deliberately optimistic bound for arbitrary per-node choices.</b> For the first five levels, permit every eligible action. A miss must pay for all feasible children. A hit pays only for the cheapest successful child. At the frontier either outcome costs one test. A terminal box has its actual outcome. Taking minima gives a lower bound on tests for the baseline Boolean, with priority order relaxed. Its implied maximum saving is 99.39% on the main sample. It is too loose to guide investment. The global optimal tree and an upper bound on arbitrary-policy wall-time savings remain unknown.')
p('For the first-split oracle the analogous frame-bootstrap interval is 0.177–0.209%. Frames are the resampling units and scenes are fixed. Repeated shapes and the small number of scene families limit external generalization.',small)

page('Inference and attainable performance','What would a model have to predict?')
p('For every query I recorded the actual axes chosen by online lookahead, then replayed them through the normal solver. Every replay had to consume its entire trace and reproduce the teacher’s Boolean, TOI and output tolerance. The tape uses future knowledge and omits the cost of generating it. It measures the runtime available to a perfect imitator with this decision sequence.')
fig('replay','Figure 3. Exploratory replay on held-out difficult queries. At a disagreement, the trace generator follows lookahead with the indicated probability, otherwise it follows the original rule. It recomputes the teacher on the path actually visited. Error bars span seven paired rounds.',448)
p('At full replay the primary time saving was 25.4%. Held-out difficult queries saved 25.3%, or 17.8% while also computing a dummy linear prediction per split. At 25%, 50% and 75% trust, replay plus inference saved 2.9%, 9.7% and 14.6% in the median. These probabilities describe disagreement handling, not model accuracy. Errors on the most expensive decisions could be much worse than independent substitutions.')
h('Measured cost of a small native policy')
p('The microbenchmark used three output scores, six features and an argmax, with fixed coefficients. A checksum consumed the outputs. Across nine timed sweeps, the median was 6.29 ns per call with scaled widths ready and 10.32 ns when forming their ratios. The streaming comparison control took 0.70 ns. The feature buffer used actual query-root tolerances and residual widths. Training, a production gate, model loading and richer features would have different costs.')
p('A separate shadow run computed the same linear scores on live nodes and retained the baseline decision. The paired median increment was 4.4 ns per split on the main set and −3.5 ns on held-out difficult queries. The repeat ranges crossed zero in both cases. The integrated difference is noise-sensitive. In the perfect-replay experiment the median extra budget for a 10% hard-set improvement was 58.2 ns per replayed split, conditional on reproducing the entire sequence and its workload.')
call('<b>Interpretation.</b> A lightweight predictor can fit inside the measured budget on difficult survivors. The missing evidence is whether inexpensive current-state features identify enough beneficial disagreements on an independent application stream. The older sample and the safety counterexample make that distinction consequential.')

page('Mathematical audit','An exact contact the default filter rejects')
p('Set s = 2<super>−10</super> and d = 2<super>−65</super>. Take the stationary, nondegenerate triangle with vertices A = (s, 0, 0), B = (−d, 0, 0), C = (s, s, 0). Move the point linearly from (−d, 0, −s) to (−d, 0, s). Every input is exactly representable in binary64. The point reaches B at exactly t = ½. The z coordinate rules out any other contact time.')
table(['Unmodified public solver configuration','Collision?','Reported TOI'],[
['Default bucket DFS, automatic filter','False','∞'],['Breadth-first traversal, automatic filter','False','∞'],['Default bucket DFS, paper Eq. (5) supplied by caller','True','0.49951171875']],[298,85,118])
p('In the corner evaluation, Bₓ − Aₓ rounds to −s. Reconstructing the face coordinate at u = 1 yields zero although the exact coordinate is −d. The maximum x residual at the root is −d. The source uses 6.661338147750939 × 10<super>−15</super> min(M,1)³, where M is the largest absolute input coordinate on that axis. At M = s its filter is about 6.20 × 10<super>−24</super>, smaller than d ≈ 2.71 × 10<super>−20</super>. The x test discards the root. The paper uses max(M,1)³. The instrumented run records one test and zero splits. '+ref('Wang et al., Eq. (5)','https://continuous-collision-detection.github.io/tight_inclusion/CCD-benchmark-paper.pdf')+' · '+ref('Pinned error-filter implementation',url+'interval_root_finder.cpp#L695'))
h('Which guarantees survive a change of axis?')
p('<b>Coverage and pruning.</b> A legal dyadic bisection covers its parent. The VF simplex test discards a child only when its minimum u + v exceeds one. Time children must overlap the requested interval. Provided corner enclosures and dyadic operations are sound, an exact collision persists in at least one retained child. Every experiment used the original predicate. Changing the axis cannot rescue a solution already discarded by that predicate.')
p('<b>Termination and distance tolerance.</b> For positive finite per-axis tolerances, each eligible bisection decreases the remaining number of halvings by one along its path. A path needs at most the sum of max(0, ceil(log₂(initial width / axis tolerance))) over finite axes, with exact arithmetic. Infinite-tolerance axes are ineligible. The implementation also accepts a box contained in the filter band or within the codomain tolerance. Changing the tree can change the returned candidate. The dyadic representation has finite integer precision, and the release build removes assertions. A detected split overflow or exhausted budget returns a conservative candidate with a reported local tolerance. This path argument requires representable operations and valid bounds.')
p('<b>Earliest time.</b> The default traversal takes the smallest pending t.lower before popping its LIFO stack. Children cannot start earlier than their parent. With complete coverage, sound pruning and representable comparison and conversion, the first acceptable box gives a lower bound on earliest contact. Spatial tolerance gives no fixed time-error bound without a conditioning assumption. The proof fails for the automatic-filter counterexample. The explicit paper-filter control preserves all measured sample answers and work for four policies, but that agreement alone cannot certify every input.',small)

page('Reference checks and prior claims','What was independently verified')
p('The instrumented census reports a candidate on every NYU query. It records 0 misses among 1,027,687 reference positives and 24,923 false positives among 24,923 negatives. On the primary sample the default had 0 misses and 938 false positives. Lookahead had 0 misses and 810 false positives. It changed 3,694 TOIs across the 11,287 primary, supplemental and stress records, including Boolean changes. On the 168 older stress records the default had 0/13 misses and 6/155 false positives. The 8,192 older simulation cases had 0/16 misses and 0/8,176 false positives.')
p('For all 10,181 sampled NYU positives I compared binary64 output to rational enclosures of the earliest admissible time. For 10,158 I decoded WXF time rules, including indexed real polynomial roots and exact radicals. Another 23 contain First[False] as the time expression. Direct rational geometric checks establish initial contact in all 23. A stratified independent check on 121 primary queries verified 72 true and 49 false outcomes, including one persistent coplanar case. The regular check uses the coplanarity polynomial, nonzero area and barycentric sign constraints. The fallback isolates boundaries of all relevant polynomial signs and handles collapsed triangles using segments.')
p('The default, both weighted rules, root variants, BFS and lookahead had zero late or indeterminate returns on these 10,181 queries. The default lead over the earliest contact had median 0.0000518, p95 0.0237 and maximum 0.99737 normalized time units. An early bound can therefore be almost a whole step early. With max_itr = 8, 360/365 sampled calls reached the cap under the default and the largest reported tolerance rose to 1.5. None of 326 reference-positive capped cases was late. On 256 separate queries scaled by 2<super>−16</super>, 1 and 2<super>16</super> with proportionally scaled distance tolerance, 238 reference positives per scale and filter had zero misses or late TOIs. The analytic counterexample was tested separately.')
h('Pilot claim ledger')
table(['Claim in supplied material','Result of independent check'],[
['Two 3ee armadillo cases are collision-free.','The exact archive coordinates and labels match the README. Both nonzero coplanarity polynomials have zero roots on [0,1]. The nearest real roots are 1.0000003335012633 and 1.0000001652275157.'],
['10,000 synthetic configurations, 2,981 training cases and 1,278 tests.','Unverified. No additional pilot artifacts are available. The generator, seed, selection rule, feature implementation, split IDs, estimator and logs are missing. The two partitions sum to 4,259. The disposition of the remaining cases is unknown.'],
['Means of 0.538, 0.930, 0.969 and 1.118 eliminated children.','Unverified. From these reported means the Extra Trees gain is 4.19%. The oracle gain over 0.930 is 20.22%. The pasted estimate of about 15% matches the oracle relative to 0.969 (15.38%).'],
['Gain on a one-step score justifies training.','A new real-data check at 10,734 roots with legal time splits gives means of 0.378 for time, 0.680 for the actual heuristic and 0.767 for the best one-step choice. It uses different states and provides no replication of the historical model.']
],[170,331])
p('Originality remains unestablished. The conclusion uses empirical feasibility and the correctness audit. A systematic patent or bibliographic priority review was outside this experiment.',small)

page('Reproducibility and scope','How to inspect and repeat the result')
p('The ZIP includes the MIT-licensed upstream snapshot, the guarded instrumentation and policy edits, the exact-contact reproducer, source manifests, every timing round, the compressed full census, rational reference bounds, three figures and the report generator. The README gives both a short counterexample run and the complete workflow.')
h('Implementation and timing protocol')
p('Tight Inclusion revision <font name="Mono" size="8">'+pin+'</font>. CMake 3.31.6 Release, GCC 14.2.0, Eigen 3.4.0 and spdlog 1.11.0. The tested library uses binary64, −O3, −DNDEBUG, native x86-64 code generation and AVX2, with upstream AVX-512 disables. The machine reports an AMD EPYC 9V74 under KVM, three logical CPUs available and a two-CPU quota. Production timings used one pinned CPU. Exact compile commands are archived. Some data checks and compilation ran on other cores. Wall times vary with host load.')
p('The primary configuration is minimum separation zero, requested distance tolerance 10<super>−6</super>, t_max = 1, max_itr = 1,000,000, automatic per-query error, default bucket DFS and no_zero_toi disabled. The unmodified baseline uses the public API and original source files. A separate timing build applies the policy edits without work counters. A third build counts each processed box, actual bisections, extra probes, deepest popped box and pending frontier. Instrumentation reproduced original Booleans, double TOIs and output tolerances on every one of the 11,287 comparative records.')
p('The 128-test definition of difficult, held-out scenes and the runtime gate were recorded before the solver runs. The gate asks for at least 10% improvement on held-out difficult cases, at most 2% aggregate slowdown, no additional false positives and no missed or late verified contact. Query order and method order were shuffled. Each group received a full warm-up round and seven measured rounds. The original BFS comparator runs the BFS implementation at this same revision. The published 2021 environment was not reconstructed.')
p('The decision-replay, imperfect-imitation, full census, scale controls and older-simulation comparisons are supplementary investigations. Replay and its control share one separately compiled harness. Offline recording and archive parsing are excluded from solver-throughput timings. The decision probabilities were chosen for sensitivity analysis. All timing claims for learned decisions would require a separate model evaluation.')
h('Scope of the decision')
p('The measurements establish work and runtime for single-threaded VF queries, including real public trajectories and a separate analytic regression case. They do not establish neural prediction accuracy, simulator-level throughput, behavior with minimum separation, hardware portability, or guarantees for arbitrary coordinate scales. The older sample and the six-scene archive also represent different stages of collision filtering. A deployment decision needs the frequency and cost of these stages in the intended application.')
h('Primary sources')
p('Wang et al. (2021), <i>A Large Scale Benchmark and an Inclusion-Based Algorithm for Continuous Collision Detection</i>. '+ref('Paper and DOI','https://doi.org/10.1145/3460775')+' · '+ref('Pinned official implementation','https://github.com/Continuous-Collision-Detection/Tight-Inclusion/tree/'+pin),small)
p('Belgrod et al., <i>Time of Impact Dataset for Continuous Collision Detection and a Scalable Conservative Algorithm</i>, v5. '+ref('Paper','https://arxiv.org/abs/2112.06300v5')+' · '+ref('NYU archive','https://archive.nyu.edu/handle/2451/74508')+' · '+ref('Sample and schema','https://github.com/Continuous-Collision-Detection/Sample-Scalable-CCD-Data/tree/d1de594b017d98b37be67f02f74e541e74804109')+' · '+ref('Earlier sample queries','https://github.com/Continuous-Collision-Detection/Sample-Queries/tree/a744562c7a842e9eee033fcea290e75a4a8e7b4e'),small)
def footer(c,d):
    w,h=A4;c.saveState();c.setStrokeColor(colors.HexColor(rule));c.line(44,42,w-44,42);c.setFillColor(colors.HexColor(muted));c.setFont('Regular',8);c.drawString(44,27,'Tight Inclusion  /  Vertex–face feasibility study');c.drawRightString(w-44,27,str(d.page));c.restoreState()
doc=SimpleDocTemplate(str(out),pagesize=A4,leftMargin=41,rightMargin=41,topMargin=42,bottomMargin=48,title='Feasibility of learned subdivision for Tight Inclusion',author='Independent feasibility investigation')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
