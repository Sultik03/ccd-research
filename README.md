# Runtime Costs of Learned Axis Selection in Conservative Vertex–Face Collision Detection

![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![C++17](https://img.shields.io/badge/C%2B%2B-17-00599C?logo=cplusplus&logoColor=white)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![19,233 queries](https://img.shields.io/badge/Queries-19%2C233-blue)][split]

Can a learned rule speed up continuous collision detection (CCD) by choosing where to split the search space?

**A depth-six decision tree reduced box tests by 19.55%, yet the solver took 6.7% longer on Intel Xeon and 8.7% longer on AMD EPYC.** Across 6,144 evaluation queries, the cost of choosing split axes outweighed the time saved by a shorter search. On one scene, `golf-ball`, the same tree was faster in every measured round on both hosts.

[Reproduce the results](#reproduce-the-results) · [Frozen evidence][release] · [Trained tree][model] · [C++ inference][cpp] · [Scene comparisons (PDF)][sceneplot]

> **For readers of the paper** — Start with [commit `84391a7`][release]. Its `publication/` directory contains the final model, configurations, timing logs and verification scripts. On `main`, [`ccd-ml/`](ccd-ml/) and the [earlier report](reports/phases-4-6.md) document separate experiments, including cost regression.

## What the tree learns

[Tight Inclusion](third_party/Tight-Inclusion/) searches boxes in time and two triangle coordinates for possible contact between a moving vertex and a moving face. The solver decides whether to reject, accept or subdivide each box. The tree only chooses **which eligible coordinate to bisect**.

- **Teacher.** For each eligible axis, a one-step analytical lookahead predicts how many children will survive. The teacher tries the default axis first and keeps the first minimum.
- **Features.** Three normalized width-to-tolerance ratios describe how much refinement remains. Three geometric scores measure how far a split could move a residual bound relative to its overlap margin. In exact arithmetic, a positive score is necessary for a split to turn a passing parent into a child that fails the overlap test. A positive score alone cannot justify discarding a child.
- **Training.** Two rounds of dataset aggregation (DAgger) added teacher labels on paths visited by 13-feature trees. The final six-feature classifier was fitted to the aggregated data. Its target was the teacher’s axis choice. Training gave mistakes equal weight even when their runtime costs differed.
- **Inference.** The [selected depth-six tree][selection] runs in C++ when multiple axes are eligible. A single eligible axis needs no prediction. The solver retains its original inclusion, simplex, tolerance and termination tests.

## Evaluation

The [frozen split][split] contains **19,233 vertex–face queries from 10 scenes**. Training, validation and evaluation use disjoint scenes.

| Partition | Queries | Scenes |
|---|---:|---|
| Training | 10,240 | armadillo-rollers, chain, cloth-ball, mat-twist, n-body-simulation |
| Validation | 2,849 | cloth-funnel, cow-heads |
| Evaluation | 6,144 | golf-ball, puffer-ball, rod-twist |

The selected tree had the lowest pooled median runtime ratio on validation (0.842). The original selection script omitted a safety filter. All four finalists passed the [retrospective checks][safety], so the choice was unchanged. Earlier experiments had already examined all three evaluation scenes and identified `golf-ball` as favorable. This limits generalization to new scenes.

The **hard subset** contains the 205 queries with the most default box tests per evaluation scene, 615 in total. They also count toward the full workload. Selecting by default work can favor competing policies.

### Teacher agreement

| Where decisions were sampled | Matches | Decisions | Agreement |
|---|---:|---:|---:|
| Validation, sampled teacher paths | 93,628 | 101,816 | 91.96% |
| Validation, learner paths | 247,001 | 276,101 | 89.46% |
| Evaluation, learner paths | 1,677,059 | 1,824,380 | 91.92% |

On those same evaluation decisions, the default rule would have matched the teacher **76.96%** of the time. The rows differ in path, sampling or scene mix, so the gaps cannot isolate covariate shift. Decisions along a path are correlated.

### Work and elapsed time

The learner saved **861,919 box tests**, recovering **93.55%** of the analytical teacher’s reduction. Deployment required at least 10% less time on hard queries and at most 2% more time overall. **The tree missed both targets on both hosts.**

| Policy | Full box tests | Hard box tests | Xeon full | Xeon hard | EPYC full | EPYC hard |
|---|---:|---:|---:|---:|---:|---:|
| Matched default (B6) | 4,408,152 | 2,048,729 | 1.000 | 1.000 | 1.000 | 1.000 |
| Maximum smear | 3,808,935 | 1,597,308 | — | — | 1.012 | 0.916 |
| Analytical teacher | 3,486,854 | 1,589,711 | 1.548 | 1.439 | 1.451 | 1.397 |
| **Learned tree** | **3,546,233** | **1,605,818** | **1.067** | **1.027** | **1.087** | **1.043** |

**Ratios below 1 are faster.** For each round, we summed loop-normalized times across scenes and divided by the corresponding default sum. The table reports medians across rounds. B6 runs the original width-to-tolerance rule through the shared policy interface. The Xeon analytical measurements used an earlier build. EPYC methods shared one executable. Dashes indicate missing measurements.

The [14 Xeon rounds][xeon] and [eight EPYC rounds][epyc] capture run-to-run variability on the same scenes. The Xeon hard-query interquartile range for the learner was 0.979–1.056, spanning parity. Maximum smear used fewer hard-set tests than the learner and ran faster on EPYC, but exceeded the pooled contact-time quality limit.

**The golf-ball exception.** Full-workload ratios on `golf-ball` were 0.713 on Xeon and 0.683 on EPYC. Each scene supplied 2,048 queries, but `golf-ball` accounted for only about 0.19% of Xeon baseline time. Its speedup barely affected the pooled result.

### How much could a decision cost?

In seven separate EPYC rounds, the solver replayed the learner’s recorded axes. Replay had to reproduce the live run’s hit flag, time of impact, achieved tolerance and split count. This kept the path fixed while changing how the solver obtained each decision.

```mermaid
flowchart LR
    A[Multiple eligible axes] -->|Live| B[Compute features and run tree]
    A -->|Replay| C[Read recorded axis]
    B --> D[Bisect on the same axis]
    C --> D
    D --> E[Continue solver traversal]
```

| Workload | Available time per split | Live cost above replay per split |
|---|---:|---:|
| Full | 53.85 ns | 81.01 ns |
| Hard | 61.20 ns | 76.79 ns |
| Golf-ball, full | 291 ns | 106 ns |

For a round with a positive split count, the **budget** is default time minus replay time, divided by learner splits. The **live cost** is live learner time minus replay time, divided by the same count. Live selection saves time when its cost falls below the budget. The table gives separate medians. The measured cost includes feature extraction, inference, dispatch and cache effects.

[Matched replay measurements][replay] · [Replay figure (PDF)][costplot]

### Contact detection and returned times

The learner detected all **3,469 labeled contacts** and returned no hits on **2,004 certified negatives**. It returned 596 candidates among 671 other negatives without separation certificates. Finite spatial tolerance permits such candidates.

The learner and default returned different times of impact on **784 shared hits**. Among 3,453 contacts with reference time enclosures, 167 estimates moved earlier and 379 later than default by more than one millionth of a step. None were late or indeterminate against those enclosures.

An estimate that leads the reference by more time can shorten a simulation step. The 95th-percentile lead fell slightly overall (0.054543 to 0.054274 of a step) but rose on hard queries (0.079049 to 0.083969).

These [observations][quality] apply to guarded binary64 vertex–face queries with zero minimum separation and spatial tolerance `1e-6`. Conservative behavior depends on the [numerical assumptions][protocol]. The study did not measure end-to-end simulation time.

## Reproduce the results

Use a fresh clone on Linux with Git and CPython 3.12. After cloning, the first check uses only the standard library and requires no benchmark downloads.

```bash
git clone https://github.com/Sultik03/ccd-research.git
cd ccd-research
git switch --detach 84391a7f43b3aef26147b4438c356c216afabeb0
export PYTHONDONTWRITEBYTECODE=1
python3 publication/scripts/verify.py
```

The verifier checks both checksum manifests, the model selection, split integrity, timing ratios, box counts, safety records and agreement totals.

To regenerate tables and plots from saved measurements, continue in the same shell. Use an external scratch directory with a new output path.

```bash
SCRATCH=$(mktemp -d)
python3 -m venv "$SCRATCH/venv"
. "$SCRATCH/venv/bin/activate"
python -m pip install --require-hashes -r publication/config/requirements.lock
python publication/scripts/reproduce.py "$SCRATCH/review"
ls "$SCRATCH/review/assets"
```

This rebuilds the **frozen evidence package** without training or timing the solver. Its bundled PDF is an earlier working draft. The six-page manuscript expands the learning table using [initial feature comparisons][initial] and [six-feature comparisons][lite], and reports later contact times from [the quality records][quality].

**Optional native verification.** The [release guide][guide] covers input reconstruction, the C++17 build and deterministic output checks on AVX2-capable x86-64 systems. Obtain the original benchmark archives under their providers’ terms. See [data access](DATA_ACCESS.md) for sources and exclusions. The trained parameters are preserved. The exact historical scikit-learn build was not recorded, which limits claims about identical retraining.

## Citation and license

Sultan Aubakirov, *Runtime Costs of Learned Axis Selection in Conservative Vertex–Face Collision Detection*. Research manuscript. For software citations, use [CITATION.cff](CITATION.cff) and identify the [evidence commit][release].

The [MIT license](LICENSE) covers original project code. [Tight Inclusion](third_party/Tight-Inclusion/LICENSE) retains its own license. Dataset terms apply separately to benchmark inputs and query identifiers.

[release]: https://github.com/Sultik03/ccd-research/tree/84391a7f43b3aef26147b4438c356c216afabeb0/publication
[guide]: https://github.com/Sultik03/ccd-research/blob/84391a7f43b3aef26147b4438c356c216afabeb0/publication/README.md
[model]: https://github.com/Sultik03/ccd-research/blob/84391a7f43b3aef26147b4438c356c216afabeb0/publication/models/lite/F6r-dagger-d6.flat
[selection]: https://github.com/Sultik03/ccd-research/blob/84391a7f43b3aef26147b4438c356c216afabeb0/publication/config/selection.json
[cpp]: https://github.com/Sultik03/ccd-research/blob/84391a7f43b3aef26147b4438c356c216afabeb0/publication/src/final.hpp
[protocol]: https://github.com/Sultik03/ccd-research/blob/84391a7f43b3aef26147b4438c356c216afabeb0/publication/config/protocol.json
[split]: https://github.com/Sultik03/ccd-research/blob/84391a7f43b3aef26147b4438c356c216afabeb0/ccd-ml/data/splits.csv.gz
[xeon]: https://github.com/Sultik03/ccd-research/blob/84391a7f43b3aef26147b4438c356c216afabeb0/publication/evidence/audit/archive-paired.csv
[epyc]: https://github.com/Sultik03/ccd-research/blob/84391a7f43b3aef26147b4438c356c216afabeb0/publication/evidence/audit/independent-paired.csv
[safety]: https://github.com/Sultik03/ccd-research/blob/84391a7f43b3aef26147b4438c356c216afabeb0/publication/evidence/audit/finalist-safety.csv
[replay]: https://github.com/Sultik03/ccd-research/blob/84391a7f43b3aef26147b4438c356c216afabeb0/publication/evidence/audit/matched-control.csv
[quality]: https://github.com/Sultik03/ccd-research/blob/84391a7f43b3aef26147b4438c356c216afabeb0/publication/evidence/audit/quality.csv
[initial]: https://github.com/Sultik03/ccd-research/blob/84391a7f43b3aef26147b4438c356c216afabeb0/publication/evidence/archive/e3-offline-round0.csv
[lite]: https://github.com/Sultik03/ccd-research/blob/84391a7f43b3aef26147b4438c356c216afabeb0/publication/evidence/archive/e8-lite-offline.csv
[sceneplot]: https://github.com/Sultik03/ccd-research/blob/84391a7f43b3aef26147b4438c356c216afabeb0/publication/paper/assets/scene-runtime.pdf
[costplot]: https://github.com/Sultik03/ccd-research/blob/84391a7f43b3aef26147b4438c356c216afabeb0/publication/paper/assets/replay-cost.pdf
