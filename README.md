
# Runtime Costs of Learned Axis Selection in Conservative Vertex–Face Collision Detection

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![C++](https://img.shields.io/badge/C++-17-00599C?logo=cplusplus&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
![Queries](https://img.shields.io/badge/Queries-19%2C233-blue)

## Overview

This research investigates the application of learned subdivision policies to conservative vertex–face continuous collision detection (CCD).

The objective is to determine whether improved subdivision decisions can reduce the computational cost of the Tight Inclusion algorithm without changing its collision predicate or stopping rules.

## Methodology

The study compares conventional subdivision policies with machine learning-based approaches:

- Default axis selection
- Maximum smear
- Explicit lookahead
- Analytical lookahead
- Ridge regression
- Decision trees
- Behavioral cloning
- Dataset aggregation (DAgger-style)

The main learned models predict the relative computational cost of each eligible subdivision axis rather than directly predicting collision existence.

```mermaid
flowchart TD
    A[CCD query] --> B[Interval box evaluation]
    B --> C{Can the box be rejected?}
    C -->|Yes| D[Discard box]
    C -->|No| E{Stopping condition met?}
    E -->|Yes| F[Handle according to solver rules]
    E -->|No| G[Axis selection policy]
    G --> H[Subdivide box]
    H --> B
```

## Dataset

The experimental dataset contains 19,233 vertex–face collision queries from 10 simulation scenes.

| Partition | Queries | Scenes |
|---|---:|---:|
| Training | 10,240 | 5 |
| Validation | 2,849 | 2 |
| Testing | 6,144 | 3 |
| Total | 19,233 | 10 |

Hard queries are defined as the most computationally expensive baseline decile within each scene.

## Experimental Results

| Policy | Full runtime ratio | Hard-query runtime ratio |
|---|---:|---:|
| Matched default | 1.000 | 1.000 |
| Maximum smear | 1.025 | 0.910 |
| Explicit lookahead | 2.714 | 2.584 |
| Analytical lookahead | 1.425 | 1.354 |
| Early ridge regression | 1.006 | 0.993 |
| Early decision tree | 0.993 | 0.987 |
| All-depth ridge regression | 1.274 | 1.271 |
| All-depth decision tree | 1.079 | 1.093 |
| Strategy tree | 0.984 | 0.999 |

Runtime ratios are relative to the matched default (B6), which preserves the original axis decisions through the experimental policy dispatch. Lower values indicate better runtime performance.

![Runtime comparison](ccd-ml/figures/heldout-runtime.png)

The evaluated learned policies did not demonstrate a reliable runtime improvement. None achieved the prespecified 10% hard-query improvement target.

Detailed results are available in the [experimental report](reports/phases-4-6.md).

## Repository Structure

| Directory | Description |
|---|---|
| `ccd-ml/` | Machine learning experiments |
| `ccd-p2/` | Numerical analysis and classical policies |
| `ccd-final/` | Reproduction records |
| `ccd-selection/` | Earlier selection experiments |
| `independent-review/` | Numerical verification |
| `kit/` | Initial experimental toolkit |
| `reports/` | Research findings |
| `third_party/` | External dependencies |

### Main implementation files

- [Classical subdivision policies](ccd-p2/src/policies.hpp)
- [Feature extraction and model inference](ccd-ml/src/learning.hpp)
- [Experimental framework](ccd-ml/src/experiment.cpp)
- [Model training](ccd-ml/scripts/fit.py)
- [Model evaluation](ccd-ml/scripts/evaluate.py)
- [Experimental protocol](ccd-ml/PROTOCOL.md)

## Reproducibility

Clone the repository:

```bash
git clone https://github.com/Sultik03/ccd-research.git
cd ccd-research
```

Verify the archived experimental evidence:

```bash
python3 verify_export.py
```

This script verifies file checksums, dataset partitions, model artifacts and timing-round completeness. It does not independently rerun the experiments.

Some original datasets and build dependencies are not included in this repository. See [DATA_ACCESS.md](DATA_ACCESS.md) for restoration instructions and source information.

## Limitations

- Experiments are restricted to vertex–face collision queries.
- Runtime measurements were obtained on a single experimental host.
- Empirical correctness results do not constitute a general mathematical safety guarantee.
- Simulation-wide performance improvements remain unverified.

## References

- Wang et al. (2021). [A Large-scale Benchmark and an Inclusion-based Algorithm for Continuous Collision Detection](https://doi.org/10.1145/3460775).
- [Tight Inclusion](https://github.com/Continuous-Collision-Detection/Tight-Inclusion).
- [Scalable CCD Benchmark](https://continuous-collision-detection.github.io/scalable_ccd/).

## License

The project's original code is distributed under the [MIT License](LICENSE).

Third-party software and datasets remain subject to their respective licenses and usage conditions.

