# Learned subdivision in conservative CCD

Phases 4–6 | Native experiment on three held-out scenes | 6 December 2026

## Decision: NO-GO for a runtime-speedup claim

The validation-selected early tree changed 14 of 33,430 eligible early decisions on the test scenes. Its inclusion-test count differed from default by +10. Its small median runtime difference fell within repeat variability. Applying models throughout traversal increased runtime. No trained method reached the 10% hard-query target.

| Policy | Full, ms | Full / matched | Hard / matched | Full / pristine |
|---|---|---|---|---|
| Pristine default | 500.9 | 1.026× | 1.033× | 1.000× |
| Matched default | 486.5 | 1.000× | 1.000× | 0.975× |
| Maximum smear | 495.7 | 1.025× | 0.910× | 0.987× |
| Explicit lookahead | 1302.2 | 2.714× | 2.584× | 2.600× |
| Analytical lookahead | 694.3 | 1.425× | 1.354× | 1.376× |
| Early linear | 490.7 | 1.006× | 0.993× | 0.973× |
| Early tree | 483.2 | 0.993× | 0.987× | 0.963× |
| All-depth linear | 621.5 | 1.274× | 1.271× | 1.254× |
| All-depth tree | 528.4 | 1.079× | 1.093× | 1.057× |
| Strategy tree | 491.4 | 0.984× | 0.999× | 0.984× |

Full time sums 6,144 solver calls per round after normalizing repeated older-scene batches. Hard time covers 615 queries. Ratios are medians of seven paired ratios; absolute times are medians of seven totals. Each experiment timed its own matched default. B6 takes the same decisions as the pristine solver through the policy dispatch and reproduced every public output.

The early tree’s hard-set ratio ranged from 0.951 to 1.048. Repeating the identical pristine solver in randomized slots changed hard-set times by -11.2% to +1.1%. These seven rounds describe host variability; they cannot establish a sub-percent speedup or a population confidence interval.

# Dataset, split and arithmetic scope

The enrollment uses every main NYU vertex–face row and all four older simulation streams from Phase 2. Only the training scenes supplied fit examples. Feature choices and confidence gates were selected on two separate validation scenes. All learned variants used the same frozen test set.

| Use | Scene | Queries | Positive | Hard | Cert. negatives |
|---|---|---|---|---|---|
| train | armadillo-rollers | 2,048 | 2,031 | 205 | 0 |
| train | chain | 2,048 | 0 | 205 | 1,902 |
| train | cloth-ball | 2,048 | 2,048 | 205 | 0 |
| train | mat-twist | 2,048 | 0 | 205 | 1,690 |
| train | n-body-simulation | 2,048 | 2,047 | 205 | 0 |
| valid | cloth-funnel | 801 | 524 | 81 | 0 |
| valid | cow-heads | 2,048 | 0 | 205 | 1,902 |
| test | golf-ball | 2,048 | 16 | 205 | 2,004 |
| test | puffer-ball | 2,048 | 1,997 | 205 | 0 |
| test | rod-twist | 2,048 | 1,456 | 205 | 0 |

Cross-partition duplicate counts were zero for both raw-coordinate SHA-256 and an exact dyadic signature invariant to triangle vertex order and shared linear translation. Repeats within one scene retain their natural frequency in runtime tests. Training samples include one representative per equivalent geometry per scene. The partition seed, frame/file identifiers, scale, labels, original root bounds, baseline counts, certificate status and exclusions are in data/.

Hard means the top ceil(n/10) in baseline inclusion tests within that scene, with a stable ID tie-break. The model sees no scene, query ID, exact label, root, baseline cost or future work. The NYU archive population scan from Phase 2 covered 1,052,610 VF queries. The present workload is the frozen sample. Older streams retain many inexpensive no-collision calls.

## Correctness scope

All calls use the Phase 2 guarded binary64 configuration, the upward-rounded per-query paper filter, minimum separation zero, the unit time interval, distance tolerance 1e−6 and a one-million iteration cap. The gate checks coordinate magnitudes, parameter tolerances and floating-point mode. Learned code can choose only eligible axes. Child predicates, stopping rules, bucket order and output semantics come from the pinned source. A finite sample provides empirical correctness evidence within these restrictions.

# Headroom before fitting a model

| Oracle | Quality screen | Same-round saving¹ | Split-round saving¹ | Split-round vs best fixed |
|---|---|---|---|---|
| Fixed-policy portfolio | No | 10.3% | 10.1% | 10.1% |
| Fixed-policy portfolio | Yes | 8.4% | 8.2% | 8.2% |
| First split only | No | 4.1% | 2.8% | -0.4% |
| First split only | Yes | 4.1% | 2.8% | -0.4% |

¹ Relative to pristine default. The 576 test-panel queries were sampled uniformly within each scene, 192 per scene. A native per-query timer used 1–64 calls per clock interval. Median times from rounds 1, 3 and 5 selected actions; disjoint rounds 2, 4, 6 and 7 priced them. The same-round minimum is a noise-favoured estimate. Negative savings mean the fixed option was faster.

The portfolio chooses B0, B3 or B5 for an entire query. The first-split oracle chooses default or a forced t/u/v first split and then follows default. Ineligible splits fall back. Timing includes the implementation of each arm. The quality screen requires no lost positive, a certified non-late TOI where available, no more than 1e−6 extra early lead per positive, no added negative hit, and no tolerance relaxation. Older positives have Boolean reference only; their time comparison uses the default output. Screening uses future outcomes.

The screened portfolio selected default on 408, smear on 100 and analytical lookahead on 68 of the 576 test queries. The complete policy set and learned split sequences have different achievable costs. This oracle measures the specified portfolio.

## A separate budget for per-node decisions

Replaying 194,722 recorded analytical decisions reproduced its Boolean, TOI and tolerance for every panel query. Median replay time was 0.811× matched default (range 0.791–0.927), leaving 50.6 ns per taped split. Live analytical lookahead took 1.448× matched default on the same panel. Tape generation was outside timing. The replay assumes exact actions on the teacher trajectory. A model that changes an action can visit different nodes.

The saved CSVs also give each scene, the held-out hard panel, all ten scenes and both oracle definitions. The timer samples and tape batches have different aggregation rules, so their savings should be interpreted separately.

# Cost-sensitive training and native inference

For each sampled state we replayed the same prefix, forced each eligible axis once, and completed the query using default. The label is each action’s realized total inclusion-test regret against the cheapest eligible action. This captures the first accepted positive or the exhaustion of a negative search. It approximates wall time and a policy that will also change subsequent splits.

Early selection used all of the first eight live split events on up to 160 distinct splitting queries per scene, including agreement cases. The all-depth experiment used one random event in each of up to eight ordinal strata across the entire baseline trace. It allowed axes within a factor of four of the dominant width-to-tolerance ratio. Eligibility and numerical tolerance checks still apply. Both experiments produced 4,847 training, 1,723 validation and 3,197 test states. The all-depth test labels reached split event 24,421.

Ridge regression and depth-three CART predicted three clipped log-cost regrets. Training used scene-balanced weights and capped square-root baseline work. Cheap features were widths, normalized width/tolerance ratios and early event position. Expanded features added three normalized residual-edge magnitudes. The all-depth model replaced event position with one minus the maximum interval width. Gates required a predicted advantage of 0 or 0.03 log units. The strategy tree predicted the cost of default, smear or analytical lookahead from the same early intervention labels.

| Policy | Chose a lowest-cost action (ties included) | Regret, tests | Default regret | Features + inference, ns |
|---|---|---|---|---|
| Early linear | 58.9% | 1.703 | 1.672 | 14.3 |
| Early tree | 58.8% | 1.672 | 1.672 | 13.1 |
| All-depth linear | 68.8% | 0.947 | 0.846 | 22.3 |
| All-depth tree | 70.9% | 0.850 | 0.846 | 12.5 |
| Strategy tree | 88.0% | 0.271 | 0.288 | — |

Regret is mean excess completion tests per sampled state. Any tied best action counts as accurate. The strategy row evaluates three policy options, which sometimes choose the same axis. The native timing subtracts the measurement loop on the same states. The early tree took 11.3 ns for isolated features and 7.2 ns for isolated inference. Their joint cost differs because of shared work and caching.

We also trained a teacher-imitation tree and performed one train-only aggregation round on the initial ungated tree’s trajectories. The union contained 8,524 distinct state/cost records. On the held-out full workload, imitation took 0.995× matched default and the ungated aggregated tree took 1.011×. The full validation rankings and train/test regret tables are included.

# Held-out time and output quality

| Policy | Full workload, median [range] | Hard queries, median [range] |
|---|---:|---:|
| Early linear | 1.006 [0.989–1.018] | 0.993 [0.955–1.093] |
| Early tree | 0.993 [0.975–1.037] | 0.987 [0.951–1.048] |
| All-depth linear | 1.274 [1.251–1.307] | 1.271 [1.248–1.292] |
| All-depth tree | 1.079 [1.037–1.104] | 1.093 [1.064–1.336] |
| Strategy tree | 0.984 [0.955–1.029] | 0.999 [0.985–1.045] |

The table gives runtime ratios against matched default and the range over seven paired rounds. The hard-query target is 0.900 or lower. Selection, features, native inference and solver work are included. Common admission and error-filter preparation, data loading, model loading and diagnostic counters are outside these timings.

| Policy | Tests | Negative hits | Changed TOIs² | Worse lead³ | p95 lead |
|---|---|---|---|---|---|
| Default | 4,408,152 | 643 | 0 | 0 | 0.054543 |
| Smear | 3,808,935 | 579 | 856 | 358 | 0.056174 |
| Analytical | 3,486,854 | 542 | 1552 | 98 | 0.048885 |
| Early linear | 4,410,248 | 643 | 0 | 0 | 0.054543 |
| Early tree | 4,408,162 | 643 | 0 | 0 | 0.054543 |
| All-depth linear | 4,998,197 | 622 | 646 | 177 | 0.054746 |
| All-depth tree | 4,413,427 | 643 | 9 | 0 | 0.054543 |
| Strategy tree | 4,408,040 | 643 | 0 | 0 | 0.054543 |

² Among shared returned hits. ³ Exact-positive lead increased by more than 1e−6 versus pristine. All learned policies retained all 3,469 published positives. On 3,453 exact NYU contacts there were zero late or interval-indeterminate times. All returned zero hits on 2,004 certified-separated negatives. No cap, overflow or relaxed tolerance occurred on the 6,144 test queries. Other exact-label negative hits are reported explicitly; they have no strict spatial-separation certificate.

The all-depth linear model made 596,722 live overrides and increased the p95 TOI lead from 0.054543 to 0.054746. For 177 exact contacts its lead worsened beyond 1e−6. Its largest excess lead was 0.051758 of the timestep. Conservative timing alone would conceal this degradation.

# Scene variation and limits

| Scene | Workload | Smear | Analytical | Early tree | All-depth tree |
|---|---|---|---|---|---|
| golf-ball | full | 1.178× | 0.777× | 1.057× | 1.121× |
| golf-ball | hard | 1.231× | 0.728× | 1.049× | 1.128× |
| puffer-ball | full | 1.176× | 1.456× | 1.000× | 1.076× |
| puffer-ball | hard | 1.176× | 1.450× | 1.013× | 1.096× |
| rod-twist | full | 0.987× | 1.405× | 0.991× | 1.084× |
| rod-twist | hard | 0.888× | 1.363× | 1.004× | 1.093× |

Smear was the post-hoc fastest fixed rule on the pooled hard subset. Its p95 lead was worse than default. Analytical lookahead was faster on golf-ball and slower on the two held-out NYU scenes. The matched default was the strongest fixed rule on the primary validation criterion. The raw tables also compare every method with the best fixed rule for each test workload.

| Sampled query | Median, µs | p95, µs | p99, µs | Negative median, µs |
|---|---|---|---|---|
| B0 | 24.47 | 302.45 | 1054.90 | 0.08 |
| B6 | 23.42 | 299.87 | 1033.62 | 0.08 |
| linear-7-gate | 23.83 | 303.71 | 1035.72 | 0.08 |
| tree-10-gate | 23.93 | 304.63 | 1044.48 | 0.08 |

The supplemental 266 cases include initial contacts, stress cases and scale fixtures. All learned finalists agreed with default on arithmetic admission, with 261 admitted and five rejected. Among admitted cases there were zero missed positives, late or indeterminate comparisons on 92 exact references, or cap/overflow exits. The original guard and assumptions remain necessary.

These scenes had appeared in earlier solver-only reports. Partitioning prevented model-fitting leakage; the three test scenes provide limited evidence of generalization to new simulations. No independent trajectories were added. Timings are single-host, warmed native solver measurements, and are dominated by costly NYU queries in the pooled result. Per-scene and older-stream tables matter for deployment. One-step completion labels do not encode the best full sequence; on-policy aggregation was bounded to one early-policy round.

Reproduction begins at README.md in the accompanying ZIP. It contains the frozen inputs and splits, model parameters, native sources, raw outputs and timings, training/selection scripts, independent evidence checks, environment and file hashes.
