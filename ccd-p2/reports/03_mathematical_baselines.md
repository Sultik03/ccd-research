# Phase 3 · Classical subdivision baselines

**The original width-to-tolerance decision remains the aggregate runtime baseline.** Maximum smear and analytical lookahead visited fewer boxes. Their decision cost outweighed that saving on the NYU confirmation sample. The cheaper analytical teacher remains useful for generating candidate decisions offline.

## Native measurements

The pilot drew 96 primary queries from each of six NYU scenes and 128 queries from each of four older simulation scenes. Every rule used the Phase 2 filter, bucket order, eligible-axis mask, original child predicate and one-million-iteration setting. One warm-up round preceded seven measured, shuffled and paired rounds on one pinned virtual CPU. Ratios are medians of paired solver times relative to the pristine solver. Loading, common admission checks and filter preparation were outside the clock. Online policy work was inside it.

| Split decision or control | NYU time, 576 rows | Older time, 512 rows | NYU traversal tests |
|---|---:|---:|---:|
| Original scaled width | 1.000× | 1.000× | 657,477 |
| Largest eligible width | 2.736× | 1.896× | 1,945,866 |
| Hansen derivative-range rule | 285.761× | 1,935.222× | 216,237,369 |
| Maximum smear | 1.022× | 1.103× | 555,415 |
| Explicit child lookahead | 2.348× | 1.699× | 463,665 |
| Analytical child lookahead | 1.238× | 1.123× | 463,665 |
| Original decision through the new dispatch | 0.972× | 0.999× | 657,477 |

The default work count comes from the output-matched instrumented control. Explicit lookahead also performed 1,337,082 child probes on the NYU pilot. The analytical version estimates child survival from cached parent corners and uses those estimates only for ranking. Direct predicate checks still decide every exclusion. All rules retained all 502 reference-positive NYU pilot contacts and returned no late TOIs. Hansen hit the cap on **158/576** NYU queries, relaxed output tolerance up to **0.6866** from $10^{-6}$, and increased the 95th-percentile TOI lead from 0.02986 to 0.41600. Other pilot rules recorded zero cap or overflow exits. No rule hit any of the 463 certified-separated older pilot queries.

## Confirmation and implications for ML

We advanced the two competitive alternatives to the remaining **10,465 NYU primary rows** and **7,680 older simulation rows**. The rows are disjoint from the pilot. They come from the same scenes; 50 NYU and one older confirmation rows share a geometry hash with the pilot. Results are paired medians of per-round summed scene times, with the observed seven-round range in brackets.

| Rule | NYU time / original | Older time / original | NYU tests saved | NYU p95 TOI lead |
|---|---:|---:|---:|---:|
| Original | 1.000 | 1.000 | — | 0.02355 |
| Maximum smear | 1.062 [1.055–1.114] | 1.117 [0.994–1.177] | 6.99% | 0.02515 |
| Analytical lookahead | 1.339 [1.327–1.345] | 1.072 [1.039–1.181] | 23.62% | 0.02241 |

All three retained every one of the 9,601 NYU reference-positive contacts with zero late or indeterminate TOIs. Exact-label negative hits were 864, 792 and 743 respectively. Maximum smear changed 1,788 NYU TOIs and analytical lookahead changed 3,479. Neither alternative hit a cap or overflow on these rows. The older cases have Boolean labels only. Analytical lookahead was faster in golf-ball, at **0.806×** baseline [0.654–0.856] across 1,920 rows, yet slower on the other three older scenes. Absolute times were small. The original complete NYU and older confirmation batches took median 1.195 s and 2.555 ms respectively.

On all **4,325,156** analytical-policy splits across the primary NYU sample, the analytical and direct teacher chose the same axis and assigned the same eligible-axis scores. This comparison ran outside the time benchmark. It establishes agreement on visited states. A live model would visit its own states. The same-action dispatch control reproduced the original Boolean, TOI and tolerance on all tested rows. In a separate paired confirmation run the dispatch control took 0.979× the original time on NYU [0.977–0.999] and 0.999× on the older simulations [0.911–1.038]. Charge future ML policies against this matched control as well as the pristine solver.

**Next ML decision.** Keep the original solver and its same-action dispatch control as speed comparators, with smear and analytical lookahead as deterministic alternatives. Before training, measure the remaining runtime opportunity for a cheap gated decision on the guarded configuration, using the predefined per-scene hard decile, full easy workloads and matched TOI quality. Phase 1’s 21.6% replay saving used precomputed decisions and a different numerical configuration. It is a hypothesis for this test, not a performance target already achieved. Scene-independent learned speedup, affordable features and useful performance on new scenes remain open. No model was trained.
