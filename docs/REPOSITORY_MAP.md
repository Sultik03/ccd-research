# Repository map and code reading guide

This is a navigation guide for the existing research export, not a new implementation. The original paths, recorded timings, generated variants and fitted parameters are preserved.

## 1. Read the study in chronological order

| Stage | Entry point |
| --- | --- |
| Pilot and Phase 1 | [Pilot README](../kit/README.md), [Phase 1 checkpoint](../ccd-final/checkpoint/README.md) |
| Independent numerical review | [Review README](../independent-review/README.md), [mathematical audit](../independent-review/MATHEMATICAL_AUDIT.md) |
| Phase 2 | [Numerical correctness audit](../ccd-p2/reports/02_numerical_correctness_audit.md) |
| Phase 3 | [Classical baselines](../ccd-p2/reports/03_mathematical_baselines.md) |
| Separate traversal comparison | [Traversal selection](../ccd-selection/README.md) |
| Phases 4–6 | [Dataset audit](../ccd-ml/reports/04_dataset_audit.md), [optimization headroom](../ccd-ml/reports/05_optimization_headroom.md), [machine learning results](../ccd-ml/reports/06_machine_learning_results.md) |
| Main conclusion | [Combined report](../reports/phases-4-6.md) |

## 2. Study the implementation in this order

| Topic | Source or entry point |
| --- | --- |
| Vertex–face API and motion inputs | [Upstream ccd.cpp](../third_party/Tight-Inclusion/src/tight_inclusion/ccd.cpp) |
| Interval representation | [Upstream interval.hpp](../third_party/Tight-Inclusion/src/tight_inclusion/interval.hpp) |
| Inclusion, rejection, subdivision and traversal | [Upstream interval_root_finder.cpp](../third_party/Tight-Inclusion/src/tight_inclusion/interval_root_finder.cpp) |
| Guarded numerical domain | [domain.hpp](../ccd-p2/src/domain.hpp), [envelope.cpp](../ccd-p2/src/envelope.cpp) |
| Classical split policies and dispatch | [policies.hpp](../ccd-p2/src/policies.hpp), [decision.inc](../ccd-p2/src/decision.inc) |
| Native learned features and action selection | [learning.hpp](../ccd-ml/src/learning.hpp) |
| Experimental harness | [experiment.cpp](../ccd-ml/src/experiment.cpp) |
| Dataset preparation and counterfactual labels | [data.py](../ccd-ml/scripts/data.py), [collect.py](../ccd-ml/scripts/collect.py) |
| Model fitting | [fit.py](../ccd-ml/scripts/fit.py) |
| Native integration | [generate.py](../ccd-ml/scripts/generate.py), [generated files](../ccd-ml/generated/) |
| Validation and held-out evaluation | [evaluate.py](../ccd-ml/scripts/evaluate.py), [deep.py](../ccd-ml/scripts/deep.py), [meta.py](../ccd-ml/scripts/meta.py) |
| Reporting | [summarize.py](../ccd-ml/scripts/summarize.py), [report.py](../ccd-ml/scripts/report.py) |

Read the pinned upstream code before the local modifications. The generated files are useful for inspecting the actual native integration; use the generator and build scripts to trace their origin rather than treating generated copies as independent implementations.

## 3. Match the claims to evidence

| Question | Evidence |
| --- | --- |
| What was the frozen evaluation design? | [PROTOCOL.md](../ccd-ml/PROTOCOL.md) |
| How were scenes separated? | [splits.csv.gz](../ccd-ml/data/splits.csv.gz), [dataset audit](../ccd-ml/reports/04_dataset_audit.md) |
| How much optimization headroom exists? | [oracle summary](../ccd-ml/results/oracle-summary.csv), [replay summary](../ccd-ml/results/replay-summary.csv) |
| Did policies improve runtime? | [runtime summary](../ccd-ml/results/runtime-summary.csv), [raw early timings](../ccd-ml/results/test-times.csv), [raw all-depth timings](../ccd-ml/results/deep-test-times.csv), [raw strategy timings](../ccd-ml/results/strategy-test-times.csv) |
| What is the cost of feature extraction and inference? | [overhead summary](../ccd-ml/results/overhead-summary.csv) |
| What correctness evidence exists? | [quality summary](../ccd-ml/results/quality-summary.csv), [test safety](../ccd-ml/results/test-safety.csv), [numerical audit](../ccd-p2/reports/02_numerical_correctness_audit.md) |
| Where are model selections and fitted artifacts? | [models](../ccd-ml/models/), [validation ranking](../ccd-ml/results/validation-ranking.csv) |

The main model experiments predict cost-sensitive action regret using ridge regression and shallow CART. Teacher imitation and a train-only aggregation round are additional comparisons, not the entirety of the study. See the combined report for the exact scope. Runtime ratios in that report are method time divided by matched-default time (smaller is better); do not confuse them with reciprocal speedup.

## 4. Work safely

- Keep archived CSVs, model files, generated native variants and provenance intact.
- Use the root verifier for this export; historical phase-specific guides may assume inputs or layouts not present here.
- Make educational rewrites and new experiments in separate branches or working copies. Do not replace the archived solver or results with simplified implementations.
- Preserve the existing numerical guards, eligible-axis restrictions and output semantics when experimenting with policies.
- For a fresh run, restore the original data and dependencies as described in [DATA_ACCESS.md](../DATA_ACCESS.md), [Phase 2 reproduction guide](../ccd-p2/REPRODUCIBILITY.md) and [ML guide](../ccd-ml/README.md). Read the scripts before executing them.

## Documentation cleanup

The root README was reorganized for navigation and the original handoff README retained verbatim at [ORIGINAL_EXPORT_README.md](ORIGINAL_EXPORT_README.md). The root SHA256SUMS entry for README.md was updated and checksums added for the new documentation and ignore rules. Existing scientific artifact checksums are unchanged. No solver, training script, model, data file or measured result was modified by this documentation cleanup.
