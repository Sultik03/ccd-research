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
