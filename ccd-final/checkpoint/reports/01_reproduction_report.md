# Adaptive subdivision in conservative CCD

**Phase 1 reproduction checkpoint · 6 December 2026**

**Decision. Hold ML training. Proceed to a numerical correctness audit after review.** The pinned default solver missed a proven vertex–face contact at eight of nine scales. Among 11,041 benchmark queries, changing only the first split saved 0.193% of enclosure tests. Replaying a teacher's full sequence of splits saved 21.6% of wall time on the historical difficult subset. The first result rules out a substantial root-only work saving on this sample. The second leaves a question worth testing against strong classical baselines. It does not establish a learned speedup.

## 1. What was reproduced

**VERIFIED.** The official checkout and upstream HEAD both resolved to `6f84001a790a9d3362b7c13d410037140d83fa2c`. The supplied methodological ZIP passed its archive integrity check and all 15 listed SHA-256 checks. I inspected the DOCX brief, two PDFs, every ZIP member, the previous subdivision kit and the separate BFS/DFS study. The prior kit's 111 manifest entries verified. A fresh directory preserved those projects. The synthetic Extra Trees pilot lacks its original generator, selected cases, configuration and logs. Its rounded means remain unverified. [Repository audit](00_repository_audit.md)

**REPRODUCED.** The original build script initially exited during CMake configuration because the default CPM cache was read-only. With only its cache redirected to writable storage, the unchanged script completed from a fresh checkout. A second Release build using local Eigen 3.4.0 and spdlog 1.11.0 reproduced the numerical outputs. The supplied environment used Intel Xeon, GCC 13.3, CMake 3.28.3 and Python 3.13.18. The rerun used AMD EPYC 9V74, Debian 13, GCC 14.2, CMake 3.31.6 and Python 3.12.14. The older subdivision timing study also used AMD EPYC 9V74 and GCC 14.2. Three visible virtual CPUs shared a two-CPU quota and 8 GiB memory. Native timers used CPU 0. The solver used C++17, double precision, Release `-O3 -DNDEBUG`, native AVX2 settings, rational mode off and the default unlimited queue. Full compiler commands, dependency revisions and hashes accompany the results.

## 2. The exact collision and its reported time

**VERIFIED.** Set $s=2^{k-10}$ and $d=2^{k-65}$. The stationary triangle lies in the plane $z=0$ and contains vertex $B=(-d,0,0)$. The moving point is $(-d,0,(2t-1)s)$. Its only plane crossing is at $t=1/2$, when it equals $B$. Exact fractions reconstructed from the actual binary64 inputs verify this at all nine scales. The public API used default bucket depth-first search, zero minimum separation, distance tolerance $10^{-6}2^k$, horizon 1 and a 1,000,000-iteration setting.

| Error filter supplied to the same solver | Hits / 9 | Returned time of impact |
|---|---:|---|
| Automatic, per query | 1 | 0.49951171875 at $k=10$. Eight misses returned infinity. |
| Published equation 5, per query | 9 | Zero at $k=-300,-40,40,60,100$. Other four returned 0.49951171875. |
| Experimental $50uM+2^{-1000}$ | 9 | 0.49951171875 at every scale. |

![Native API returns for the exact contact. The dashed line marks the exact time of 0.5.](../figures/scale-contacts.png)

**VERIFIED.** For zero separation the source uses $c\min(M,1)^3$ per coordinate. Equation 5 uses $c\max(M,1)^3$, with $c=60u$ for VF and $56u$ for EE, $u=2^{-53}$. The automatic API path computes $M$ from the query's eight endpoint positions. The paper also describes using whole-scene maxima for consistency. In the reproduced root-box calculation the largest floating x residual is $-d$. The automatic envelope excludes zero at exactly the eight failed scales. At $k=0$ the residual is about $-2.71\times10^{-20}$ and the automatic envelope only $6.20\times10^{-24}$. Choosing a different split downstream cannot recover a root discarded here. [Pinned source](https://github.com/Continuous-Collision-Detection/Tight-Inclusion/blob/6f84001a790a9d3362b7c13d410037140d83fa2c/src/tight_inclusion/interval_root_finder.cpp#L695) · [Wang et al., Eq. 5](https://doi.org/10.1145/3460775)

## 3. Arithmetic evidence and its limits

| Reproduction | Fresh result |
|---|---|
| Exact-rational comparison, seed 1 | Among 20,000 scalar VF and 20,000 scalar EE trials, observed maxima of absolute error divided by $uM$ were 5.5662222011 and 3.5808912459. |
| Midpoint identity, seed 3 | All 3,000 VF boxes passed in exact arithmetic. Largest absolute difference between rounded midpoint averaging and direct floating evaluation was $8.881784197001252\times10^{-16}$. |
| Forward-error polynomial | At binary64 unit roundoff, the script gives $E/(uM)\leq49.000000000000021$ for VF and $42.000000000000014$ for EE. Full higher-order coefficients are in the raw result. |
| Native fused multiply-add disassembly | Counts matched at 0 in the corner-evaluation object, 60 in the interval-root-finder object and 0 in the public CCD object. Of the 60, 59 belong to the error-filter function and one to formatting code. |

**REPRODUCED.** The five numerical outputs and the wrapper's one-line disassembly matched the supplied bytes. The seventh, manually formatted disassembly had one difference. The filter function's object-code address changed from `0x4370` to `0x4020`. Its instruction count and symbol assignment matched. The seeded arithmetic tests model scalar operations in Python. The random error trials draw dyadic parameters with denominator at most $2^{40}$. The midpoint loop visits eight endpoints per box, corresponding to four distinct edges parallel to the selected axis. [Output-by-output hashes](../raw/numerical/comparison.csv)

**CONDITIONAL THEOREM.** The polynomial calculation assumes round-to-nearest binary64, the specified operation order, exact conversion of dyadic parameters, exact power-of-two scaling/division, and no underflow or overflow. Under these assumptions its bounds fit inside the published zero-separation constants. The exact midpoint identity follows from affinity along an edge. Rounded parent averages can guide a ranking; using them to exclude a child requires an independently valid enclosure.

**INCONCLUSIVE.** Portable bounds for deep dyadic numerators, subnormal intermediates, overflow, alternative compiler contractions and positive minimum separation remain open. The nine successes with the experimental linear filter do not establish a production error bound. Source inspection shows the bucket search processes the smallest pending time lower bound; a surviving box may be accepted by parameter width, residual width or inclusion in the zero envelope. Iteration-cap and split-overflow exits may return a hit with a larger output tolerance. Eligible bisections alone establish neither predicate soundness nor identical returned times across policies.

## 4. Rebuilt benchmark population and output quality

**REPRODUCED.** A fresh pass joined every VF member to its published Boolean labels in six NYU scene archives, covering 2,891 frames. All 1,052,610 per-query census records matched the previous decompressed file, including traversal counters. The census executable rejects a coordinate that cannot round-trip exactly to binary64. Archive SHA-256 hashes, query and label file hashes, and sorted metadata also matched. The full census was run twice, first with the archived executable and then with a fresh rebuild. Both binaries were byte-identical, and both runs reproduced every archived row. Freshly built, separately instrumented and unmodified executables agreed on the sampled baseline outputs.

| Full census | Fresh value |
|---|---:|
| Exact-label positives / negatives | 1,027,687 / 24,923 |
| Baseline hits on positives / negatives | 1,027,687 / 24,923 |
| Queries using at least 128 main tests | 940,764 (89.37%) |
| Total main tests / share on those queries | 601,698,751 / 99.01% |
| Main tests per query, median / 99th percentile / maximum | 385 / 3,880 / 402,623 |
| Path depth, median / maximum | 54 / 64 |
| Recorded cap / split-overflow exits | 0 / 0 |

The baseline returned a candidate on every census query. Its 24,923 false positives are relative to exact contact labels. This checkpoint did not certify that those negatives exceeded a specified separation margin. These prefiltered, overwhelmingly positive cases cannot establish performance on an ordinary collision pipeline. [Per-scene census](../processed/census-by-scene.csv)

**REPRODUCED.** The native policy comparison uses 11,041 primary rows, up to 2,048 sampled per scene, plus 78 supplementary positives and 168 older stress rows for a total of 11,287. The historical hard subset comprises 5,778 primary rows from cloth-ball, puffer-ball and rod-twist with at least 128 baseline tests. It is a previously examined three-scene subset. On all 11,287 records, lookahead changed **3,694 returned TOIs**, including 128 changed Booleans; 3,658 TOI changes were in the primary sample. On primary rows the default had 938 false positives and lookahead 810. Both had zero false negatives.

For 10,181 sampled NYU positives, I re-decoded 10,158 WXF time references and verified initial contact for the 23 failures with exact rational point-in-triangle or segment arithmetic. Against their earliest-time intervals, both default and lookahead had zero misses, late times or unresolved comparisons. The median lead was 0.00005178 for default and 0.00004249 for lookahead. The corresponding 95th percentiles were 0.02370 and 0.02250. The maximum lead was 0.99737 for both, with time normalized to a unit step. A conservative early return can still severely shorten a simulation step. [Time-of-impact results](../processed/toi-quality.csv)

## 5. How much opportunity survived?

**REPRODUCED.** The first-split experiment forces each eligible root axis, then runs the default rule to termination. All root-only variants matched the default hit, TOI and returned tolerance. Full-tree lookahead ranks each eligible split by the number of surviving children, retaining the default axis on ties. It re-evaluates children during normal traversal. Primary baseline work was 10,933,691 enclosure tests. Lookahead used 8,312,591 traversal tests **plus 24,067,353 prospective child probes**. That distinction explains how a search can visit fewer boxes and take longer.

| Metric and population | Previous | Fresh |
|---|---:|---:|
| First-split oracle, primary work saved | 0.193% | 0.193% |
| Three-rule oracle, primary wall time saved | 9.51% | 8.81% |
| Lookahead, primary traversal work saved | 23.97% | 23.97% |
| Online lookahead / unmodified baseline, primary time | 2.586× | 2.409× |
| Exact teacher replay, difficult-subset time saved | 25.3% | 21.6% |
| Replay plus dummy six-feature linear score, difficult-subset time saved | 17.8% | 19.5% |
| Remaining cost allowed for a 10% gain, ns per replayed difficult-subset split | 58.2 | 37.2 |

The median unmodified primary batch took 1.404 seconds. Every non-timing value matched the historical record on all rows for all eight rerun solver configurations. The three-rule oracle chooses, offline, the fewest tests among default, double-time and double-spatial scores with matching Boolean and output tolerance. This saved 10.87% of primary tests. Requiring identical TOI reduced it to 4.47%. Its reported timing uses the first criterion and includes table lookup. Selecting by actual per-query time is a different oracle.

**Timing uncertainty.** One warm-up and seven retained, paired, shuffled native rounds were run per method and group. Setup, input parsing and tape generation were outside the timed loops. Primary dispatch ranged from 7.13–11.07% saved. Online lookahead ranged from 2.364–2.463× baseline; the same-binary control gave a median ratio of 2.415×. Difficult-subset replay ranged from 21.3–24.4% saved and replay with the dummy score from 18.7–21.7%. These are observed repeat ranges on one shared host. The main timing rerun skipped unrelated strategies in the original shuffled schedule. [Raw batch times](../raw/legacy/batches.csv) · [Trace replay](../raw/legacy/replay_heldhard.csv)

![Repeat-to-repeat variation of three offline controls, historical difficult subset.](../figures/timing-ranges.png)

For each round the 10% budget is $(0.9T_{\rm control}-T_{\rm replay})/N_{\rm teacher\ splits}$, with 2,558,676 recorded decisions on the difficult subset. The fresh round range was 36.5–48.2 ns. Computing the dummy score added a paired median of 7.17 ns per replayed split on this subset. Playback still supplied every axis. A live model must select actions on its own visited states and pay for features, inference, fallback and dispatch. The tape saving measures the value of this one known trajectory; other policies can do better or worse. No learned performance or general upper bound follows.

## 6. Scientific review and decision

**Recommendation for the next authorized phase.** Retain adaptive *per-node* subdivision as a conditional research question. The exact contact failure blocks a conservativeness claim for the automatic predicate. The tiny first-split result rules out a root-only optimization as the main project on this sample. The tape experiment provides enough evidence to compare cheap mathematical rules; the gain over the strongest such rule is still unknown.

1. **Validate the numerical contract.** Keep the dyadic fixture as a regression. Audit deep parameter conversion, explicit no-contraction builds, underflow/overflow, translation and scaling, zero-time behavior and the cap/overflow returns. Keep initial claims to VF with zero minimum separation. Compare the published and candidate filters against exact mathematical references. Treat the rational tolerance-based solver as a separate diagnostic with explicitly controlled rounding filter and stopping conditions.
2. **Freeze the classical comparisons.** Benchmark the default, maximum width, Hansen, maximum smear, existing explicit lookahead, cached analytical lookahead and a plumbing-only default control. The corner edge differences for smear already include width. Analytical child averages may rank eligible axes; the validated predicate retains every exclusion decision. Record eligibility, ties, fallback, actual output tolerance, Boolean changes and TOI lead.
3. **Establish residual opportunity.** Freeze scenes and test the hardest 10% within each scene as specified for future evaluation. Keep full workloads, inexpensive negatives, certified-separated cases and per-scene results visible. Measure oracle headroom relative to the fastest admissible classical rule under the same accuracy constraints. Previously inspected scenes must be disclosed.
4. **Only then evaluate ML.** If the corrected solver and baselines leave reproducible headroom, compare a small cost-sensitive tree and linear rule against the strongest fixed and deterministic policies. Estimate regret from alternative completion costs on a bounded sample. Use leave-one-scene-out testing, training-only tuning and native end-to-end timing. Freeze the proposed gates before learning. They require at least 10% faster on the new difficult subset, at most 2% slowdown overall, zero new missed or late verified contacts, and acceptable TOI and separation quality. If these fail, report the negative result.

**Checkpoint status.** Phases 0 and 1 are complete. Predicate correction, strong mathematical baselines and learned policies remain untested at this checkpoint. The evidence supports a correctness audit and does not establish originality, deployment readiness or a publishable ML improvement. [Execution protocol](../EXPERIMENT_PROTOCOL.md) · [Reproduction commands](../REPRODUCIBILITY.md) · [Research log](../RESEARCH_LOG.md)
