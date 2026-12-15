# Continuous collision detection

This repository contains experiments on subdivision policies for the Tight Inclusion vertex-face CCD solver. The goal was to reduce solver runtime by selecting the next subdivision axis (t, u or v), without changing the collision predicate or stopping rules.

The tested learned policies did not demonstrate a reliable speedup. The early decision tree achieved a median runtime ratio of 0.993 on the full test workload and 0.987 on hard queries, relative to the matched default. Neither result meets the 10% hard-query improvement target. See the [experiment report](reports/phases-4-6.md) for paired timings, output quality and limitations.

## Start here

For review, begin with the [reviewer guide](REVIEW.md). It maps the paper's claims to the archived evidence and explains what can be checked without the omitted inputs.

| File or directory | Contents |
| --- | --- |
| [reports/phases-4-6.md](reports/phases-4-6.md) | Main findings and limitations |
| [ccd-p2/reports/02_numerical_correctness_audit.md](ccd-p2/reports/02_numerical_correctness_audit.md) | Numerical assumptions and error bounds |
| [ccd-p2/reports/03_mathematical_baselines.md](ccd-p2/reports/03_mathematical_baselines.md) | Classical subdivision rules |
| [ccd-ml/PROTOCOL.md](ccd-ml/PROTOCOL.md) | Dataset partition, training and evaluation |
| [ccd-ml/scripts/fit.py](ccd-ml/scripts/fit.py) | Ridge and decision-tree training |
| [ccd-ml/src/learning.hpp](ccd-ml/src/learning.hpp) | Feature extraction and native model inference |
| [ccd-ml/src/experiment.cpp](ccd-ml/src/experiment.cpp) | Solver calls, counterfactual labels and timing |
| [ccd-ml/results/](ccd-ml/results/) | Saved measurements and evaluation tables |
| [ccd-ml/models/](ccd-ml/models/) | Fitted models |
| [third_party/Tight-Inclusion/](third_party/Tight-Inclusion/) | Pinned upstream solver |

The pilot, earlier reproduction work and audits are in `kit/`, `ccd-final/`, `independent-review/` and `ccd-selection/`.

## Inspect the saved results

```bash
git clone https://github.com/Sultik03/ccd-research.git
cd ccd-research
python3 verify_export.py
python3 review/check_runtime.py
```

The verifier uses the Python standard library. It checks recorded file hashes, split membership, model artifacts and timing-round completeness. The runtime checker independently recalculates the saved summary from the raw timing tables. Neither command reruns or certifies the original solver experiments.

The exported split contains 19,233 queries: 10,240 training, 2,849 validation and 6,144 test. Hard queries are the most expensive baseline decile within each scene. The primary runtime table is [runtime-summary.csv](ccd-ml/results/runtime-summary.csv); the corresponding output-quality table is [quality-summary.csv](ccd-ml/results/quality-summary.csv).

## Reproduction and data access

This is a partial-data research archive. The original coordinate matrices, per-query reference data and some build inputs are not included. Historical reproduction guides refer to the original workspace and cannot be run as written on a fresh clone. See [DATA_ACCESS.md](DATA_ACCESS.md) for source links, input checksums and restoration notes.

The experiments use guarded binary64 arithmetic, a distance tolerance of 1e-6 and zero minimum separation. Results are limited to the tested vertex-face workloads and host. They do not establish a general collision-safety guarantee or a simulation-wide speedup.

Upstream attribution and historical research records are retained in their original locations.
