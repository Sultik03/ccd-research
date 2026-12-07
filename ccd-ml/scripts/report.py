"""Render the archived measurement tables as a PDF, phase reports and standalone figure."""
from common import *
import json,html
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate,Paragraph,Table,TableStyle,Spacer,PageBreak,Image
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

def read(k):return pd.read_csv(R/(k+'.csv'))
sel=json.loads((M/'selection.json').read_text());dsel=json.loads((M/'deep/selection.json').read_text());ssel=json.loads((M/'strategy/selection.json').read_text())['selected']
rt=read('runtime-summary').set_index(['experiment','scene','subset','method'])
qual=read('quality-summary').set_index(['experiment','scene','method']);reg=read('action-regret').set_index(['experiment','split','method'])
oh=read('overhead-summary').set_index(['experiment','model'])
def result(exp,method,sub='full',scene='pooled'):return rt.loc[(exp,scene,sub,method)]
models=[('Early linear','early',sel['linear']),('Early tree','early',sel['tree']),('All-depth linear','deep',dsel['linear']),('All-depth tree','deep',dsel['tree']),('Strategy tree','strategy',ssel)]
fig,axes=plt.subplots(1,2,figsize=(9,3.5),sharey=True,layout='constrained')
for ax,sub in zip(axes,['full','hard']):
    for j,(label,exp,m) in enumerate(models):
        v=result(exp,m,sub); x=100*(v.ratio_B6-1)
        ax.errorbar(x,4-j,xerr=np.array([[100*(v.ratio_B6-v.min_B6)],[100*(v.max_B6-v.ratio_B6)]]),fmt='o',capsize=3,color='#1c5870')
    ax.axvline(0,color='#555555',lw=1)
    if sub=='hard':ax.axvline(-10,color='#9a6328',lw=1.5,ls='--')
    ax.set_title('Full workloads' if sub=='full' else 'Within-scene hard deciles')
    ax.grid(axis='x',alpha=.22);ax.set_yticks(range(5),[a[0] for a in models[::-1]]);ax.set_xlabel('Runtime change from matched default (%)')
fig.savefig(P/'figures/heldout-runtime.png',dpi=170,bbox_inches='tight');plt.close(fig)
styles=getSampleStyleSheet()
for n,file in [('Study','DejaVuSans.ttf'),('StudyBold','DejaVuSans-Bold.ttf')]:
    pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/dejavu/'+file))
body=ParagraphStyle('BodyCCD',fontName='Study',fontSize=9,leading=14,spaceAfter=8,textColor=colors.HexColor('#202b32'))
h1=ParagraphStyle('TitleCCD',fontName='StudyBold',fontSize=21,leading=26,spaceAfter=13,textColor=colors.HexColor('#124458'))
h2=ParagraphStyle('SectionCCD',fontName='StudyBold',fontSize=12,leading=15,spaceBefore=4,spaceAfter=6,textColor=colors.HexColor('#124458'))
tiny=ParagraphStyle('TableCCD',fontName='Study',fontSize=8,leading=11)
head=ParagraphStyle('HeadCCD',parent=tiny,fontName='StudyBold',textColor=colors.white)
story=[];sections={};current=''
def para(s):story.append(Paragraph(html.escape(s),body));sections[current].append(s)
def title(s):story.append(Paragraph(html.escape(s),h1));sections[current].append('# '+s)
def sub(s):story.append(Paragraph(html.escape(s),h2));sections[current].append('## '+s)
def page(report,name):
    global current
    if story:story.append(PageBreak())
    current=report;sections.setdefault(current,[]);title(name)
def table(headers,rows,widths):
    data=[[Paragraph(html.escape(str(v)),head if i==0 else tiny) for v in row] for i,row in enumerate([headers,*rows])]
    tab=Table(data,colWidths=[w*mm for w in widths],hAlign='LEFT',repeatRows=1)
    tab.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#285267')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f0f4f4')]),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
    story.extend([tab,Spacer(1,8)])
    sections[current].append('\n'.join(['| '+' | '.join(map(str,headers))+' |','|'+'---|'*len(headers),*['| '+' | '.join(map(str,r))+' |' for r in rows]]))
def pct(v):return f'{100*v:.1f}%'
def fmt(v):return f'{v:,.0f}'
def ratio(v):return f'{v:.3f}×'
def qv(e,m):return qual.loc[(e,'pooled',m)]
e='06_machine_learning_results';g='04_dataset_audit';h='05_optimization_headroom'
page(e,'Learned subdivision in conservative CCD')
para('Phases 4–6 | Native experiment on three held-out scenes | 6 December 2026')
sub('Decision: NO-GO for a runtime-speedup claim')
early=qv('early',sel['tree'])
para(f'The validation-selected early tree changed {int(early.axis_changes):,} of {int(early.opportunities):,} eligible early decisions on the test scenes. Its inclusion-test count differed from default by {int(early.tests-qv("early","B0").tests):+,}. Its small median runtime difference fell within repeat variability. Applying models throughout traversal increased runtime. No trained method reached the 10% hard-query target.')
rows=[]
for label,exp,m in [('Pristine default','early','B0'),('Matched default','early','B6'),('Maximum smear','early','B3'),('Explicit lookahead','early','B4'),('Analytical lookahead','early','B5'),*models]:
    a=result(exp,m);b=result(exp,m,'hard');rows.append([label,f'{a.ms:.1f}',ratio(a.ratio_B6),ratio(b.ratio_B6),ratio(a.ratio_B0)])
table(['Policy','Full, ms','Full / matched','Hard / matched','Full / pristine'],rows,[46,23,34,35,36])
para('Full time sums 6,144 solver calls per round after normalizing repeated older-scene batches. Hard time covers 615 queries. Ratios are medians of seven paired ratios; absolute times are medians of seven totals. Each experiment timed its own matched default. B6 takes the same decisions as the pristine solver through the policy dispatch and reproduced every public output.')
z=result('early',sel['tree'],'hard');aa=pd.read_csv(R/'test-times.csv');aa=aa[aa['round']>0].copy();aa['ms']=aa.ns/aa.loops/1e6;aa=aa[aa.subset=='hard'].pivot_table(index='round',columns='method',values='ms',aggfunc='sum');delta=100*(aa['B0-repeat']/aa.B0-1)
para(f'The early tree’s hard-set ratio ranged from {z.min_B6:.3f} to {z.max_B6:.3f}. Repeating the identical pristine solver in randomized slots changed hard-set times by {delta.min():+.1f}% to {delta.max():+.1f}%. These seven rounds describe host variability; they cannot establish a sub-percent speedup or a population confidence interval.')
page(g,'Dataset, split and arithmetic scope')
para('The enrollment uses every main NYU vertex–face row and all four older simulation streams from Phase 2. Only the training scenes supplied fit examples. Feature choices and confidence gates were selected on two separate validation scenes. All learned variants used the same frozen test set.')
rows=[]
for part in ['train','valid','test']:
    for sc,z in q[q.part==part].groupby('scene'):
        rows.append([part,sc,fmt(len(z)),fmt(z.label.sum()),fmt(z.hard.sum()),fmt(z.certified_above_tol.sum())])
table(['Use','Scene','Queries','Positive','Hard','Cert. negatives'],rows,[19,46,26,24,19,39])
para('Cross-partition duplicate counts were zero for both raw-coordinate SHA-256 and an exact dyadic signature invariant to triangle vertex order and shared linear translation. Repeats within one scene retain their natural frequency in runtime tests. Training samples include one representative per equivalent geometry per scene. The partition seed, frame/file identifiers, scale, labels, original root bounds, baseline counts, certificate status and exclusions are in data/.')
para('Hard means the top ceil(n/10) in baseline inclusion tests within that scene, with a stable ID tie-break. The model sees no scene, query ID, exact label, root, baseline cost or future work. The NYU archive population scan from Phase 2 covered 1,052,610 VF queries. The present workload is the frozen sample. Older streams retain many inexpensive no-collision calls.')
sub('Correctness scope')
para('All calls use the Phase 2 guarded binary64 configuration, the upward-rounded per-query paper filter, minimum separation zero, the unit time interval, distance tolerance 1e−6 and a one-million iteration cap. The gate checks coordinate magnitudes, parameter tolerances and floating-point mode. Learned code can choose only eligible axes. Child predicates, stopping rules, bucket order and output semantics come from the pinned source. A finite sample provides empirical correctness evidence within these restrictions.')
page(h,'Headroom before fitting a model')
ora=read('oracle-summary');o=ora[(ora.subset=='test')&(ora.scene=='pooled')]
rows=[]
for fam,lab in [('portfolio','Fixed-policy portfolio'),('first_axis','First split only')]:
    for guard in [False,True]:
        v=o[(o.family==fam)&(o.quality==guard)].iloc[0]
        rows.append([lab,'Yes' if guard else 'No',pct(1-v.same_round_min_ns/v.default_ns),pct(1-v.separated_round_ns/v.default_ns),pct(1-v.separated_round_ns/v.best_fixed_ns)])
table(['Oracle','Quality screen','Same-round saving¹','Split-round saving¹','Split-round vs best fixed'],rows,[43,27,32,31,39])
para('¹ Relative to pristine default. The 576 test-panel queries were sampled uniformly within each scene, 192 per scene. A native per-query timer used 1–64 calls per clock interval. Median times from rounds 1, 3 and 5 selected actions; disjoint rounds 2, 4, 6 and 7 priced them. The same-round minimum is a noise-favoured estimate. Negative savings mean the fixed option was faster.')
para('The portfolio chooses B0, B3 or B5 for an entire query. The first-split oracle chooses default or a forced t/u/v first split and then follows default. Ineligible splits fall back. Timing includes the implementation of each arm. The quality screen requires no lost positive, a certified non-late TOI where available, no more than 1e−6 extra early lead per positive, no added negative hit, and no tolerance relaxation. Older positives have Boolean reference only; their time comparison uses the default output. Screening uses future outcomes.')
v=o[(o.family=='portfolio') & o.quality].iloc[0]
para(f'The screened portfolio selected default on {int(v.choice0)}, smear on {int(v.choice1)} and analytical lookahead on {int(v.choice2)} of the 576 test queries. The complete policy set and learned split sequences have different achievable costs. This oracle measures the specified portfolio.')
v=read('replay-summary').set_index('scene').loc['pooled']
sub('A separate budget for per-node decisions')
para(f'Replaying {int(v.decisions):,} recorded analytical decisions reproduced its Boolean, TOI and tolerance for every panel query. Median replay time was {ratio(v.replay_over_B6)} matched default (range {v.min_ratio:.3f}–{v.max_ratio:.3f}), leaving {v.budget_ns_per_decision:.1f} ns per taped split. Live analytical lookahead took {ratio(v.B5_over_B6)} matched default on the same panel. Tape generation was outside timing. The replay assumes exact actions on the teacher trajectory. A model that changes an action can visit different nodes.')
para('The saved CSVs also give each scene, the held-out hard panel, all ten scenes and both oracle definitions. The timer samples and tape batches have different aggregation rules, so their savings should be interpreted separately.')
page(e,'Cost-sensitive training and native inference')
para('For each sampled state we replayed the same prefix, forced each eligible axis once, and completed the query using default. The label is each action’s realized total inclusion-test regret against the cheapest eligible action. This captures the first accepted positive or the exhaustion of a negative search. It approximates wall time and a policy that will also change subsequent splits.')
para('Early selection used all of the first eight live split events on up to 160 distinct splitting queries per scene, including agreement cases. The all-depth experiment used one random event in each of up to eight ordinal strata across the entire baseline trace. It allowed axes within a factor of four of the dominant width-to-tolerance ratio. Eligibility and numerical tolerance checks still apply. Both experiments produced 4,847 training, 1,723 validation and 3,197 test states. The all-depth test labels reached split event 24,421.')
para('Ridge regression and depth-three CART predicted three clipped log-cost regrets. Training used scene-balanced weights and capped square-root baseline work. Cheap features were widths, normalized width/tolerance ratios and early event position. Expanded features added three normalized residual-edge magnitudes. The all-depth model replaced event position with one minus the maximum interval width. Gates required a predicted advantage of 0 or 0.03 log units. The strategy tree predicted the cost of default, smear or analytical lookahead from the same early intervention labels.')
rows=[]
for label,exp,m in models:
    v=reg.loc[(exp,'test',m)];a=oh.loc[(exp,m)] if exp!='strategy' else None
    rows.append([label,pct(v.best_action_accuracy),f'{v.mean_test_regret:.3f}',f'{v.default_mean_regret:.3f}',f'{a.net_joint:.1f}' if a is not None else '—'])
table(['Policy','Best-axis / option ties count','Regret, tests','Default regret','Features + inference, ns'],rows,[41,38,29,31,34])
para('Regret is mean excess completion tests per sampled state. Any tied best action counts as accurate. The strategy row evaluates three policy options, which sometimes choose the same axis. The native timing subtracts the measurement loop on the same states. The early tree took %.1f ns for isolated features and %.1f ns for isolated inference. Their joint cost differs because of shared work and caching.'%(oh.loc[('early',sel['tree'])].net_features,oh.loc[('early',sel['tree'])].net_inference))
para('We also trained a teacher-imitation tree and performed one train-only aggregation round on the initial ungated tree’s trajectories. The union contained 8,524 distinct state/cost records. On the held-out full workload, imitation took %.3f× matched default and the ungated aggregated tree took %.3f×. The full validation rankings and train/test regret tables are included.'%(result('early','imitation').ratio_B6,result('early','tree-aggregate').ratio_B6))
page(e,'Held-out time and output quality')
story.append(Image(str(P/'figures/heldout-runtime.png'),width=173*mm,height=70*mm));sections[current].append('![Held-out runtime changes](../figures/heldout-runtime.png)')
para('Dots are median changes against matched default; whiskers span seven paired rounds. The dashed line marks the 10% hard-query target. Selection, features, native inference and solver work are included. Common admission and error-filter preparation, data loading, model loading and diagnostic counters are outside these timings.')
rows=[]
for label,ex,m in [('Default','early','B0'),('Smear','early','B3'),('Analytical','early','B5'),*models]:
    v=qv(ex,m);rows.append([label,fmt(v.tests),int(v.negative_hits),int(v.changed_tois),int(v.worse_lead_gt_tol),f'{v.lead_p95:.6f}'])
table(['Policy','Tests','Negative hits','Changed TOIs²','Worse lead³','p95 lead'],rows,[43,32,26,26,23,23])
para('² Among shared returned hits. ³ Exact-positive lead increased by more than 1e−6 versus pristine. All learned policies retained all 3,469 published positives. On 3,453 exact NYU contacts there were zero late or interval-indeterminate times. All returned zero hits on 2,004 certified-separated negatives. No cap, overflow or relaxed tolerance occurred on the 6,144 test queries. Other exact-label negative hits are reported explicitly; they have no strict spatial-separation certificate.')
v=qv('deep',dsel['linear'])
para(f'The all-depth linear model made {int(v.axis_changes):,} live overrides and increased the p95 TOI lead from {qv("early","B0").lead_p95:.6f} to {v.lead_p95:.6f}. For {int(v.worse_lead_gt_tol)} exact contacts its lead worsened beyond 1e−6. Its largest excess lead was {v.max_worse_lead:.6f} of the timestep. Conservative timing alone would conceal this degradation.')
page(e,'Scene variation and limits')
rows=[]
for scene in sorted(q[q.part=='test'].scene.unique()):
    for subset in ['full','hard']:
        rows.append([scene,subset,*[ratio(result(exp,m,subset,scene).ratio_B6) for exp,m in [('early','B3'),('early','B5'),('early',sel['tree']),('deep',dsel['tree'])]]])
table(['Scene','Workload','Smear','Analytical','Early tree','All-depth tree'],rows,[36,28,23,28,28,30])
para('Smear was the post-hoc fastest fixed rule on the pooled hard subset. Its p95 lead was worse than default. Analytical lookahead was faster on golf-ball and slower on the two held-out NYU scenes. The matched default was the strongest fixed rule on the primary validation criterion. The raw tables also compare every method with the best fixed rule for each test workload.')
none=read('query-runtime-quantiles');rows=[]
for name in ['B0','B6',sel['linear'],sel['tree']]:
    a=none[(none.method==name)&(none.population=='all')].iloc[0];b=none[(none.method==name)&(none.population=='negative')].iloc[0]
    rows.append([name,f'{a.median_us:.2f}',f'{a.p95_us:.2f}',f'{a.p99_us:.2f}',f'{b.median_us:.2f}'])
table(['Sampled query','Median, µs','p95, µs','p99, µs','Negative median, µs'],rows,[42,30,27,27,47])
para('The supplemental 266 cases include initial contacts, stress cases and scale fixtures. All learned finalists agreed with default on arithmetic admission, with 261 admitted and five rejected. Among admitted cases there were zero missed positives, late or indeterminate comparisons on 92 exact references, or cap/overflow exits. The original guard and assumptions remain necessary.')
para('These scenes had appeared in earlier solver-only reports. Partitioning prevented model-fitting leakage; the three test scenes provide limited evidence of generalization to new simulations. No independent trajectories were added. Timings are single-host, warmed native solver measurements, and are dominated by costly NYU queries in the pooled result. Per-scene and older-stream tables matter for deployment. One-step completion labels do not encode the best full sequence; on-policy aggregation was bounded to one early-policy round.')
para('Reproduction begins at README.md in the accompanying ZIP. It contains the frozen inputs and splits, model parameters, native sources, raw outputs and timings, training/selection scripts, independent evidence checks, environment and file hashes.')
for k,v in sections.items():(P/'reports'/(k+'.md')).write_text('\n\n'.join(v)+'\n')
def footer(canvas,doc):
    canvas.setFont('Study',8);canvas.setFillColor(colors.HexColor('#53626a'));canvas.drawString(18*mm,12*mm,'Conservative continuous collision detection  |  Phases 4–6');canvas.drawRightString(192*mm,12*mm,str(doc.page))
doc=SimpleDocTemplate(str(P/'feasibility.pdf'),pagesize=A4,leftMargin=18*mm,rightMargin=18*mm,topMargin=17*mm,bottomMargin=21*mm,title='Cost-sensitive subdivision in conservative continuous collision detection')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
