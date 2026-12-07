# Final scientific audit of learned subdivision in Tight Inclusion CCD

**Recommendation. Proceed to paper preparation. The learned split policy fails the project's general acceleration gate.** Its 19.55% reduction in box tests survives independent native replay. On two CPU environments, the frozen policy increased pooled wall time and reduced it on one older scene. Replaying the learner's own decisions isolates the main cost on these panels. This combination supports an empirical paper about when geometric split prediction pays for itself.

## 1. What was verified

I checked the ZIP's integrity, rebuilt the submitted C++ source against the original research workspace, and used the archived model parameters without fitting or selecting a model. The 19,233 packed geometries matched their frozen SHA-256 values. The project cohort agreed with the transferred split manifest on all 15 non-index fields. There were zero cross-partition overlaps by scene, query ID, raw geometry hash or the project's translation- and triangle-permutation-invariant geometry signature. All six locally retained NYU source archives matched their pinned sizes and hashes.

The binary reproduced **all 11 non-ID detail fields** for all four submitted test policies on all 6,144 queries and all five validation policies on all 2,849 queries. These include hits, returned TOI and tolerance, counts and termination flags. A separate verification compared the fast teacher's complete axis strings and public outputs to B5 on 19,233 queries, **4,330,726 splits, zero mismatching queries**. This establishes finite-corpus equivalence. It supplies neither an independent exact-real solver nor a proof that analytical midpoint arithmetic always agrees with directly evaluated child corners.

I recomputed the submitted times from the raw nanosecond batches, work and quality from individual query records, and agreement from native traces. I ran two additional timing controls with the frozen policy. Every recorded method used the same final solver executable in the first replication. In the second, a separate recorder prepared tapes and an audit driver timed the unchanged solver object with the same replay implementation for all three tapes. No candidate or hyperparameter changed.

## 2. Runtime and work

B6 is the original axis rule reached through the matched dispatch. B3 is max smear, B5 analytical child lookahead and B0 the pristine solver under the same wrapper. In each round I divided batch time by the number of loops, summed scene times, then divided by the paired baseline. The tables report medians of those ratios. Ratios below 1 indicate shorter elapsed time. Hard queries are the top 205 by baseline tests per scene, with the project's frozen tie break. They are included in the full batch.

| Panel | Queries | Submitted Xeon, ML/B6 [IQR] | Independent EPYC, ML/B6 [IQR] | ML tests/B6 |
|---|---:|---:|---:|---:|
| Pooled full | 6,144 | 1.067 [1.032, 1.127] | 1.087 [1.083, 1.109] | 0.8045 |
| Pooled hard | 615 | 1.027 [0.979, 1.056] | 1.043 [1.027, 1.087] | 0.7838 |
| Golf-ball full / hard | 2,048 / 205 | 0.713 / 0.565 | 0.683 / 0.556 | 0.565 / 0.439 |
| Puffer-ball full / hard | 2,048 / 205 | 1.112 / 1.085 | 1.141 / 1.172 | 0.855 / 0.865 |
| Rod-twist full / hard | 2,048 / 205 | 1.066 / 1.020 | 1.073 / 1.028 | 0.795 / 0.776 |

**Use measured rather than scheduled round counts.** E12 contains rounds 0–14. Discarding round 0 leaves **14** paired observations. The pooled full ratio ranged from 0.899 to 1.304 and favored ML in 3/14 rounds. Hard ranged from 0.895 to 1.155 and favored ML in 5/14. The second CPU used eight measured rounds after one discarded, with zero pooled wins for ML on either panel. On that CPU repeated identical B6 runs gave median ratios 0.995 full and 1.009 hard. The original 10% hard-time reduction and at most 2% full slowdown thresholds fail on both hosts. IQRs describe repeated timing of the same cases. They do not estimate uncertainty over future scenes.

| Policy | Full box tests | Hard box tests | Xeon time/B6, full / hard | EPYC time/B6, full / hard |
|---|---:|---:|---:|---:|
| B6 default | 4,408,152 | 2,048,729 | 1.000 / 1.000 | 1.000 / 1.000 |
| B3 smear | 3,808,935 | 1,597,308 | absent from final timing block | 1.012 / 0.917 |
| B5 analytical teacher | 3,486,854 | 1,589,711 | 1.548 / 1.439, historical binary | 1.451 / 1.396 |
| Fast teacher | 3,486,854 | 1,589,711 | 1.341 / 1.253, includes tape writes | — |
| Selected F6r depth-six tree | 3,546,233 | 1,605,818 | 1.067 / 1.027 | 1.087 / 1.043 |
| Teacher tape, preprocessing excluded | 3,486,854 | 1,589,711 | 0.797 / 0.785 | 0.802 / 0.782 |

The selected policy saved 861,919 tests. B5 saved 921,298. Their ratio is **93.55%** for the full workload and **96.49%** for hard queries. This is recovery of B5's measured *work* advantage. It supplies no percentage of optimal runtime or globally attainable work savings. Recovery varied from 71.66% on puffer-ball to 97.76% on rod-twist. Smear used fewer tests than ML on the hard subset. Its pooled p95 TOI lead was worse than default, which matters when comparing it under the quality gate.

**Baseline fairness.** The original E12 clocked the selected tree, B6 and teacher replay in the final executable. B0, the historical matched B6, historical live B5 and the earlier cost-sensitive tree used other builds. Direct within-round ML/B0 ratios are 1.035 full and 0.965 hard, with both IQRs crossing 1. Quote the baseline with every ratio. In the EPYC same-executable comparison, ML/B3 was 1.080 full and 1.145 hard. A comparison to historical B5 alone would overstate the value of learning. The archive's fast teacher pushes one byte per split into a scratch vector during timed batches. Its timing includes this recording cost. The held-out teacher replay precomputes and verifies its tape outside the measured region.

**Golf-ball.** The submitted ratios correspond to **28.7% and 43.5% less time**, or **1.40× and 1.77× speedup**, full and hard. Both subsets favored ML in every measured round on each host. Of 2,048 full queries, only 168 split under B6. B6 performed 8,218 tests and ML 4,641. All 1,406 teacher splits lie in the hard subset. Golf-ball contributed about **0.19%** of the submitted full default time and the median paired full-batch saving was **0.431 ms**. Rod-twist contributed about 82%. Baseline elapsed time divided by box tests is approximately 153 ns for golf-ball, 169 ns for puffer-ball and 151 ns for rod-twist. Golf-ball's conspicuous difference is the **2.61 tests saved per teacher split**, versus 0.48 and 0.52. Its data support a narrow-phase workload example. They give no end-to-end simulation speedup or prediction for older scenes as a class. Its 16 positives have Boolean reference only.

## 3. What “92% teacher agreement” measures

The final learner is a six-feature, depth-six tree fit to categorical teacher choices on training trajectories augmented by DAgger. Its fitting criterion is ordinary classification. The earlier cost-sensitive trees used a different target. Selection by validation wall time makes the final choice cost-aware at selection time, without turning its training loss into a cost-sensitive loss.

| Population and weighting | Agreement | Recall where teacher differs from default |
|---|---:|---:|
| Round-zero F6, validation teacher trajectories, sampled | 93,773 / 101,816 = 92.10% | 75.34% |
| Selected DAgger tree, same validation states, archived feature convention | 93,628 / 101,816 = 91.96% | 75.31% |
| Selected tree, validation, all eligible multi-axis decisions on its own paths, audit | 247,001 / 276,101 = 89.46% | 68.25% |
| Selected tree, original test panel, all eligible multi-axis decisions on its own paths, audit | 1,677,059 / 1,824,380 = **91.92%** | **65.58%** |

The first two rows used 971 splitting validation queries, with up to 400 retained states per sampled query. The last two rows are exhaustive for the learner's multi-axis visits. I evaluated the teacher at the very node the frozen learner visited. The archive did not supply this test agreement. Teacher agreement by test scene was 85.74% golf-ball, 91.06% puffer-ball and 92.13% rod-twist. Default already agrees on 76.96% of the learner's test states. The learner recovered 275,633 of 420,304 teacher deviations. Do not treat millions of correlated decisions as independent test scenes.

The feature ablation supports improved imitation for the tested corner-hull features. F7 depth two matched default at 68.67%, contradicting the report's stated maximum of 68.2% over depths 1–8. F10 depth eight reached about 70.2%. This comparison does not establish the impossibility of learning from widths. DAgger brought little improvement on these validation diagnostics. The released model **does** use DAgger. Its training set comprised 3,254,371 sampled state records, which can include repeated states. Full validation own-path agreement for the F13 round-zero and round-two models was 89.88% and 89.38%. The quoted 90.4% and 90.2% lack an archived state list and matching scoring command. Identify the original subsample or use the exhaustive values with their denominators. Evidence for “DAgger unnecessary” or negligible distribution shift across scenes is insufficient.

## 4. Decision cost and break-even

For a fixed workload and round, let \(T_D\) be live default time, \(T_L\) live learner time, \(T_{R_L}\) elapsed replay time for the learner's own axes, and \(S_L\) the number of splits on that path. Define
\[
 b_L=(T_D-T_{R_L})/S_L,\qquad c_L=(T_L-T_{R_L})/S_L.
\]
Then \(T_L<T_D\) iff \(c_L<b_L\). This is an accounting identity. The empirical increment includes the difference between live and tape machinery. It is an end-to-end replacement cost per split. A microbenchmark of a tree call measures a different quantity.

**Original Xeon evidence.** Recalculation of \((T_D-T_{R_T})/S_T\) using **teacher** tape lengths gives 77.11 ns full and 83.42 ns hard. Full-scene budgets are 95.45 ns puffer-ball, 80.92 ns rod-twist and 432.13 ns golf-ball. The NYU-only combined values are 76.69 and 82.76 ns. The full pooled proxy \(((N_D-N_T)/S_T)(T_D/N_D)\) gives \(0.5140\times153.49=78.89\) ns. \(T_D/N_D\) includes traversal and per-query overhead. On golf-ball the proxy is 399 ns against a measured 432 ns. Treat it as an approximation, with hardware, workload and timing protocol specified.

The reported “105 ns gross” adds separate medians, 77.11 and 27.80 ns. The **paired** median of \((T_L-T_{R_T})/S_T\) is **112.26 ns full and 88.55 ns hard**. These are different trajectories: 1,792,437 teacher splits versus 1,825,073 learner splits on the full set. Neither estimate isolates feature extraction or classifier execution. A different validation control, E7, yields 118.4 ns paired median for tape-plus-F13-tree minus tape, IQR 93.6–150.5 ns. Live tree minus that augmented tape has median 0.7 ns with IQR −28.1 to 49.0. E7 used the round-zero F13 pointer model.

**Same-trajectory control, independent EPYC.** I recorded default, teacher and learner axes offline. Each replay was checked against its source hit, TOI, tolerance and tape length before timing. The time loop used the same solver object for every arm, three loops per method and seven retained shuffled paired rounds. Denominators below are **learner splits**, including single-eligible splits.

| Quantity, paired median [IQR] | Full, 1,825,073 splits | Hard, 812,824 splits |
|---|---:|---:|
| Learner tape / live default | 0.807 [0.765, 0.823] | 0.803 [0.784, 0.806] |
| Learner tape / default tape | 0.824 [0.815, 0.860] | 0.789 [0.774, 0.818] |
| Learner tape / teacher tape | 0.961 [0.944, 1.025] | 1.024 [1.001, 1.048] |
| Live learner / live default | 1.082 [1.051, 1.085] | 1.039 [1.025, 1.073] |
| Own-path budget \(b_L\), ns | **53.85** [52.09, 69.17] | **61.20** [56.86, 61.72] |
| Live increment \(c_L\), ns | **81.01** [70.83, 91.13] | **76.79** [71.90, 78.10] |

On golf-ball full, the corresponding own-path budget was 291 ns and the increment 106 ns. This control strengthens the explanation that live decision costs outweighed traversal savings on the aggregate workloads and were affordable on golf-ball. It does not assign a precise fraction to prediction error or establish a hardware-independent threshold. Default tape / live default was 0.961 full here. In the archive's E1b control it was 0.963, range 0.856–1.089, and teacher tape / default tape was 0.781. A few percent is a point estimate, not an upper bound on replay bias. On the train/validation error-injection panel the 50% random-axis variant was 1.159×, versus 0.735× for 50% reversion to default. These two perturbation distributions do not define a universal required agreement rate.

**Overhead caveat.** In mode 37 only one feature is consumed. For F6 the sink reads width feature f5, allowing a compiler to discard unused corner work. For an F6r model the sentinel value 60 would index outside the 13-element array in that mode. The reported F6 feature-only experiment used the nonreciprocal model. The selection path in mode 35 uses the proper indices. Differences from earlier isolated microbenchmarks also span CPUs, feature sets and classifiers. Retain matched end-to-end controls and remove the proposed universal 5–8× measurement correction.

## 5. Correctness, time quality, and independence

All four test arms had zero misses on 3,469 published positives, zero late or indeterminate comparisons against 3,453 exact earliest-contact enclosures, zero hits on 2,004 certified-separated negatives, zero cap/overflow exits and no returned tolerance above the requested distance tolerance. I used exact rational comparisons to the stored TOI enclosures. All certified-separated test negatives are from golf-ball. A Boolean reference negative may still return a conservative candidate at finite tolerance.

| Policy | Hits on 2,675 reference negatives | Median / p95 TOI lead on 3,453 exact contacts | Hard p95 on 339 exact contacts |
|---|---:|---:|---:|
| Default | 643 | 0.001345 / 0.054543 | 0.079049 |
| Smear | 579 | 0.001349 / 0.056174 | 0.085196 |
| Teacher | 542 | 0.001189 / 0.048885 | 0.079457 |
| Selected | 596 | 0.001317 / 0.054274 | 0.083969 |

Lead is the lower endpoint of the reference enclosure minus the reported TOI, in units of the step. The maximum selected lead was 0.968470. Compared with default, 47 negative candidate hits disappeared, none were added, and **784 common hits changed TOI**. Among exact contacts, the learned estimate was earlier by over \(10^{-6}\) on **167** and later by over that amount on **379**. The worst additional lead was **0.020508**. The pooled p95 quality gate passes. Applying that threshold specifically to the hard subset would fail. Preserve the originally defined pooled gate and disclose the subset regression. Distance tolerance is not a uniform TOI-error bound.

**Validation correction.** The archive counted 501 exact validation contacts. The original phase fallback establishes 23 additional cloth-funnel contacts at \(t=0\) whose WXF expressions the submitted script could not decode. I independently checked rational point-in-triangle membership at time zero for the 23 original geometries. All policies returned hit at zero for them. With **524** exact validation contacts the selected p95 becomes **0.149673**, versus **0.156123** for default. The test denominator and test results are unaffected.

**Safety scope.** The policy ranks only axes satisfying \(w_a>\tau_a\). Existing inclusion checks, simplex admissibility, chronological lower-time traversal and termination retain their numerical assumptions. Under the documented guard use round-to-nearest binary64, gradual underflow, strict evaluation, zero or bounded input magnitudes in \([2^{-128},2^{128}]\), actual parameter tolerances at least \(2^{-52}\), and the upward-rounded per-coordinate error band \(60u\max(1,M_k)^3\), \(u=2^{-53}\). Bisection has bounded per-axis depth and the cap can return a conservative candidate with relaxed achieved tolerance. The observed corpus incurred no such exits. Earlier evidence supports the scale-exact counterexample to the pinned automatic filter and the conditional guard argument. An earlier translated fixture with true contact at 0.5 returned zero under the paper filter. A learned certificate, extension to edge–edge or positive minimum separation, or exact TOI across scales is unsupported. The older rational Tight Inclusion implementation ignores minimum separation and uses a different search and stopping rule. Use the published Boolean labels, exact earliest-root enclosures and independent separation certificates for their respective purposes.

**Scene reuse.** Five scenes trained the learner, two served validation and three formed the original test partition. The training and DAgger scripts use training scenes for fitting. E11 ranks four live variants on validation. Its selected 0.842 ratio reflects cloth-funnel's 99.5% share of validation default wall time. The selected ratios were 0.841 on cloth-funnel and 1.116 on cow-heads. Earlier project phases had already analyzed all three test scenes and reported the golf-ball effect. The final investigation's E1 and E1b read **192 rows from each test scene** before final selection, along with the other seven scenes. The native comparison also checked all test outputs during setup. A test-start log at 11:16 UTC predates the research log's 11:36 selection entry. It does not identify a run or establish when the final model was evaluated. No evidence shows test rows being fitted. The accurate designation is a **retrospective evaluation of a validation-selected model on previously examined, scene-disjoint data**. Treat repeated timings as technical replicates, the hard set as nested, and golf-ball as a previously identified subgroup. Generalization to new scenes is open.

## 6. Publication corrections and artifact readiness

| Proposed contribution | Disposition |
|---|---|
| Numerical audit as a new ML contribution | Cite the prior conditional analysis and fixture. Give the guard and failure semantics in a short methods paragraph. The present experiment adds no unconditional proof. |
| Exact analytical teacher | Report the implementation's observed agreement with the existing B5 and its work/quality results. Multi-affinity justifies child midpoints in real arithmetic. Rounded parent midpoints may differ from direct child evaluations. The heuristic guides branching and never certifies exclusion. |
| Free-decision methodology | Keep the teacher, default and learned trajectory replays and the live controls. Tape preparation is privileged and excluded. The published experiment measures teacher-specific headroom, with no optimality claim. |
| Break-even law | Keep the paired own-trajectory accounting and present the box-count proxy as a workload estimate. Remove claims that a specific nanosecond threshold explains every policy or machine. |
| Learned features, imitation and DAgger | Keep the validation ablation, separately labeled own-path test agreement and recovery of aggregate teacher work. Report the failed acceleration gate and the golf-ball observation. Restrict statements about widths, DAgger and causes to the measured models and panels. |
| General ML performance or priority | No general CCD acceleration, unseen-scene confirmation, end-to-end simulation gain, or state-of-the-art/first claim is established. This audit checked the submitted evidence rather than conducting a priority search. |

**Correct before distributing the artifact to reviewers.**

1. Make paths relocatable. The experiment scripts and saved selection hard-code the author's home directory. The root-decoder import also hard-codes a *different* private export location and collides by name with the local script. Document a pinned, reviewer-accessible base snapshot, its dependency on upstream data, and the two-stage build. Include a dependency lock, the compiler and flags, machine details, checksums and a clean-path smoke test. This ZIP is a delta to the earlier project.
2. Separate frozen evaluation from training and timed selection. The one-command script rewrites models and selection. E12 times the JSON winner, while the following E6 correctness command hard-codes F6r-DAgger. On a noisier machine these can measure different policies. Read one immutable selection and hash for both; encode the feature variant explicitly. Renaming F6r currently changes feature execution even with identical parameter bytes.
3. Enforce advertised checks. The downloader records a failed digest without raising. The historical native-output comparison prints mismatches without failing. E11 ranks by speed and does not read the safety table or enforce the stated filter. Add failing assertions, expected row/reference counts and an explicit safety record for every finalist. The distributed validation details cover two F6 variants. The fetch log lists five of six digests; all six prior cached archives checked independently here.
4. Restore the original 23 exact fallback references. Preserve the trace sampling manifest or equivalent hashes, model hash, estimator version, training seeds and selection chronology. Large traces can be regenerated. Several claimed diagnostics lack the exact command or saved intermediate, including the reported on-policy 0.904/0.902 values, proxy-only threshold search and some model-equivalence checks. The one-command script also skips archived E4 DAgger and E4 selection timing tables. Qualify or omit unreconstructable numbers. Distinguish output-equivalent samples from bit-identical feature computations, especially for reciprocal arithmetic.
5. Report **14** retained E12 rounds, **7** E1, **12** E1b and **6** E2. Use direct paired ratios and cost differences. Include smear, matched default and the appropriate pristine comparison, output disagreements, coverage and measurement limits. Use “mixed-source test panel” for pooled numbers; NYU-only Xeon ML/default was 1.0674 full and 1.0281 hard.

## 7. IEEE paper plan, five pages including references

**Suggested title:** *Runtime Costs of Learned Axis Selection in Conservative Vertex–Face Collision Detection*.

| Space | Section and contents |
|---|---|
| 0.65 page | Abstract, research question and related work. State the native median ratios alongside the work reduction. Situate Tight Inclusion, interval subdivision, imitation learning and DAgger. |
| 0.95 page | Solver and learner. Define the guard, eligible axes, teacher child-survival score, six geometric features, depth-six tree, masks and tie breaking. Bound what an axis choice can change. |
| 0.70 page | Protocol. Give the 5/2/3 split, reuse history, state sampling, hard-set definition, timer boundaries, source weights and comparison builds. Define each correctness denominator. |
| 1.70 pages | Results. Lead with the fixed-policy work/runtime comparison and two-host scene panel. Follow with matched replay costs, validation/test imitation and output quality. Give golf-ball's absolute contribution. |
| 0.50 page | Limits and conclusion. Three reused test scenes, serial CPU narrow phase, conditional numerical domain, finite tolerance and no simulation-wide metric. Explicitly state the deployment decision. |
| 0.50 page | References and artifact access. Put the training grid, complete raw rounds, portability details, numerical derivation and extended TOI tails in the supplement. |

**Essential equations.** Define the eligible set \(A=\{a:w_a>\tau_a\}\), default choice \(\arg\max_{a\in A}w_a/\tau_a\), and teacher \(\arg\min_{a\in A}\sum_{j=0}^{1}\mathbf1[\text{child }(a,j)\text{ admissible and predicted live}]\), with default-first ties. The features are three normalized width/tolerance ratios and three scores \(g_a=\max_{k:r_k>0}(E_{ak}/2-s_k)/r_k\). Here \(E_{ak}\) is the largest residual-coordinate corner-edge difference for axis \(a\), \(r_k=h_k-l_k\), \(s_k=\min(h_k+\epsilon_k,\epsilon_k-l_k)\); use the implementation's fallback when all ranges vanish. Define teacher-work recovery \((N_D-N_L)/(N_D-N_T)\), own-path break-even \(c_L<b_L\), and conservative TOI lead \(\ell=t^*_{\rm lo}-\hat t\). Keep the guard in prose or in the solver equation.

**Tables and figures.** Table I should combine work and live ratios for B6, B3, teacher, learner and replay with build/host labels. Table II should give positive, negative, certified-separated and exact-TOI denominators, aggregate p95, per-contact regressions and hard p95. Put the three distinct agreement populations into a compact results paragraph. Figure 1 should show paired medians and IQRs by scene and host with a parity line. Figure 2 should show the default/teacher/learner tapes alongside live inference and the own-path budget versus increment. Both figures are supplied. A four-page version can combine the two figures and move the ablation table to the supplement. A sixth page is best spent on reproducibility and the TOI distribution.

**Audit trail.** Submitted archive SHA-256: `10b042a98325ea78753326378d0f8e7445e78af26a18cb2c5f7a1e998e57ede3`. Frozen model SHA-256: `4e0157b6afb1eecf06af90bda83feca43bb1873da123e31970288b38acc49e3f`. Tight Inclusion revision: `6f84001a790a9d3362b7c13d410037140d83fa2c`. Prior project snapshot: `65afc940373a19ddc0667c5d3a20b0806ac40072`. Submitted raw sources are `results/e12-test-times.csv`, `e6-{test,valid}-detail.csv.gz`, `e{3,5,8}-*offline*.csv`, E1/E1b/E7/E9/E11 raw tables, `models/selection.json`, native dispatch and training scripts. The audit supplement supplies the new raw rounds, verification programs, result tables, and figure sources. The audit used retained original numeric inputs and previously built dependencies. It did not perform a clean network-to-retrained-model reconstruction of the submitted ZIP.
