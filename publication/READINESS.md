# Publication-readiness report

**Runtime Costs of Learned Axis Selection in Conservative Vertex–Face Collision Detection**

**Ready for scientific writing and author review.** The paper preserves the negative deployment decision and the positive golf-ball observation. A four-page IEEEtran working manuscript, editable LaTeX, two vector figures, three CSV/LaTeX table pairs, full experiment settings and frozen result records accompany this report.

| Verified result | Finding |
|---|---|
| Work on 6,144 test queries | Default 4,408,152 boxes, selected 3,546,233, teacher 3,486,854. The learner saves 19.55% and recovers 93.55% of the teacher's savings. |
| Full / hard live runtime relative to matched default | Xeon 1.067 / 1.027, EPYC 1.087 / 1.043. Both miss the prespecified acceleration gate. |
| Golf-ball full / hard | Xeon 0.713 / 0.565, EPYC 0.683 / 0.556. The scene supplied roughly 0.19% of pooled full Xeon default time. |
| Cost on identical learner trajectories | EPYC pooled full budget 53.85 ns per learner split, live increment 81.01 ns. |
| Quality | Zero missed positives, late comparisons or certified-separated hits on their respective denominators. Earlier by more than 1e-6 on 167 exact contacts. Hard p95 TOI lead worsened from 0.079049 to 0.083969. |

## Audit Section 6 closure

| Issue | Release action and verification |
|---|---|
| Personal paths, private-base dependency, missing lock | Full snapshot includes the base code, original split manifest, portable release scripts, explicit pinned compiler/dependency inputs, a hashed CPython dependency lock and a separate WXF source pin. Built the native binaries from source into a path containing a space, without old objects. Rebuilt all 19,233 geometries and their reference cohort from cached upstream source archives and the pinned older Git tree. |
| Timing and correctness could select different models | A single immutable JSON record supplies model SHA-256, mode, gate, layout and feature variant. Both the frozen batch and detail runners use it. After renaming the model to a neutral filename, validation outputs still matched. The main release and paper regeneration paths perform no training or benchmarking. |
| Integrity and safety checks could silently pass | Six source digests and sizes are enforced before use. All 11 detail columns matched on the archived final methods, and six historical fields matched for four earlier controls. The teacher reproduced B5 for 19,233 queries and 4,330,726 decisions. Each of the four finalists passed all validation safety gates, including p95 lead. Filtering by safety before ranking the unchanged E11 timings returned the frozen winner. These checks were performed retrospectively. |
| Reference gaps and missing sampling provenance | Direct exact rational initial-contact checks restore 23 cloth-funnel references, giving 524 exact validation contacts. All four finalists returned hit at time zero for all 23. Recovered ordered per-query sampling digests for both teacher panels and six DAgger collections from the saved models. Counts match 437,603 initial training, 101,816 validation and 3,254,371 aggregated training states. This is a reconstruction, not a contemporaneous trace archive. |
| Missing diagnostics, miscounted rounds and overstated claims | The protocol indexes every archived timing block, including all three E4 studies. Retained counts include E1 7, E1b 12, E2 6, E12 14. Frozen raw clocks and paired comparisons feed the article assets. Claims are scoped to the measured corpus and implementations. Two EPYC baseline medians now round directly from the raw values. The correction has no effect on conclusions. |

## What can and cannot be reproduced

The original model bytes are frozen at SHA-256 `4e0157b6afb1eecf06af90bda83feca43bb1873da123e31970288b38acc49e3f`. Geometry SHA-256 values, source documents, model parameters, configs, original clocks, independent clocks and authoritative tables are identified by manifests. A reviewer can verify the paper's numbers offline, then reconstruct licensed inputs and check deterministic native outputs. Regenerating a new series of runtimes would produce different numbers on a different machine.

Three historical limitations remain. The exact original training package build and prespecified selection timestamp are unavailable. The submitted traces lacked contemporaneous per-state hashes. Some exploratory claims lacked a recoverable original sample or command. The release documents these limits, replaces the trace provenance with a reproducible reconstruction and omits unsupported claims. The test scenes had been used in previous phases. This evidence supports a retrospective result on scene-disjoint data. It cannot establish a new prospective replication. The authoring work added no fitted model, tuned strategy or timed trial.

## Handoff and remaining decisions

The separate local branch is `publication/frozen-ccd-evidence`, based on private repository commit `65afc940373a19ddc0667c5d3a20b0806ac40072`. The repository archive contains the complete snapshot, including the required base code. Upstream coordinate archives, complete third-party ground-truth catalogs and publisher PDFs stay with their respective sources.

Remote upload requires the owner's approval for this branch. Author names/order, affiliations, corresponding author, venue, required disclosures and the venue's artifact-access or anonymization arrangements remain editorial decisions. The manuscript intentionally leaves author metadata blank. No public distribution or conference submission has been made.
