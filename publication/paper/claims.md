# Evidence index for the paper

Paths below are relative to the publication directory. Use the manuscript equations for operational definitions. Preserve the unit of analysis in every claim.

| Claim | Measurement and source | Wording boundary |
|---|---|---|
| The frozen learner removes 19.55% of visited boxes | 3,546,233 vs 4,408,152. Teacher 3,486,854. Raw rows in `evidence/archive/e6-test-detail.csv.gz`; `evidence/audit/work.csv`. | 93.55% recovery of this teacher's work saving. No global optimality or percentage runtime recovery. |
| The pooled deployment gate failed on both measured hosts | Per-round sums in `e12-test-times.csv` and `replication-times.csv`. 14 and eight paired measured rounds. | Xeon 1.067 full, 1.027 hard. EPYC 1.087 full, 1.043 hard. Original gate 0.90 hard and 1.02 full; hard Xeon IQR crosses parity. |
| Classical baselines matter | The final EPYC block contains default, default repeat, smear, analytical, learner and teacher replay in one executable. The Xeon includes pristine and a historical B5. | EPYC smear hard is 0.916468 and B5 hard is 1.396536. Tables round once from raw values, correcting two last-place double-roundings in the accepted audit. Fast Xeon teacher includes scratch-tape writes. Xeon did not clock smear in E12. |
| Teacher agreement depends on the state population | `native-validation-agreement.csv`, `validation-on-policy.csv`, `native-test-agreement.csv.gz`. | Selected validation teacher states 91.96%; all learner-path validation 89.46%; all learner-path test 91.92%. Test teacher-deviation recall 65.58%. The 92.10% validation row belongs to the round-zero tree. |
| Decision cost exceeded traversal savings on the pooled panels | EPYC `matched-tape-times.csv`, derived `matched-control.csv`, full 1,825,073 learner splits. Compare within round. | Full own-path budget 53.85 ns, live increment 81.01 ns. Xeon 77.11 ns is a teacher-path budget. The paired learner-minus-teacher-tape contrast is 112.26 ns. None is a portable classifier-call latency. |
| Golf-ball is a workload-specific exception | Archived and independent clocks by scene, `budget.csv` and `work.csv`. | Xeon 28.7%/43.5% lower full/hard time. Full saving 0.431 ms; ~0.19% of pooled default time. Earlier studies had identified this effect. No simulation-wide extrapolation. |
| Observed output behavior | `quality.csv`, `validation-quality.csv`, `finalist-safety.csv`; exact enclosures and independent separation certificates rebuilt only in scratch. | 0/3,469 misses, 0/3,453 late or indeterminate, 0/2,004 certified-separated hits. 596/2,675 label-negative candidates vs 643 default. 167 exact contacts worsened by over 1e-6, hard p95 0.083969 vs 0.079049. |
| Conditional solver reasoning | `../ccd-p2/src/domain.hpp`, `config/config.hpp`, `../independent-review/MATHEMATICAL_AUDIT.md`, `src/decision_prefix.inc`. | Guarded binary64 VF only, minimum separation zero. Teacher is empirically equivalent to B5 on 4,330,726 splits. Numerical guarantees require the original assumptions. |
| Chronology, feature choice and model family | Five training/two validation/three previously examined test scenes. `config/protocol.json`, `provenance/historical-log.md`, E1, E1b, E8, E11/E12, historic test-start log. | Fit is categorical imitation; selection uses validation cost. The 192 rows per test scene in E1/E1b preclude citing an untouched test set. An 11:16 test-start log lacks a run ID; the reported 11:36 freeze is author-reported. A later audit cannot reconstruct a trustworthy preregistration timestamp. |

The submitted 0.904/0.902 on-policy figures lack an identifiable original sample. The exhaustive validation figures replace them. The proxy-only threshold experiment, universal statements about width features, the necessity of DAgger, blanket bit-identical reciprocal arithmetic, a universal 5–8× microbenchmark adjustment, and novelty or priority claims are excluded. The six-feature mode-37 diagnostic observes only one feature and its original reciprocal indexing would be invalid. The release rejects reciprocal mode 37; the measured selected policy uses mode 35. No scientific inference uses that diagnostic as an isolated total feature cost.

## Sources for the writing team

The solver paper provides the algorithmic and benchmark context. The NYU deposit and older sample describe the two workload sources. Ross et al. define the dataset-aggregation method. The paper does not rely on an unverified priority claim.

- [Wang et al., ACM Transactions on Graphics](https://doi.org/10.1145/3460775)
- [NYU full scene and time-of-impact dataset](https://hdl.handle.net/2451/74508)
- [Pinned older queries](https://github.com/Continuous-Collision-Detection/Sample-Queries/tree/a744562c7a842e9eee033fcea290e75a4a8e7b4e)
- [Ross, Gordon and Bagnell, AISTATS 2011](https://proceedings.mlr.press/v15/ross11a.html)
