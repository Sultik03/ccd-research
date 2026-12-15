# Runtime Costs of Learned Axis Selection in Conservative Vertex–Face Collision Detection

Research code, experimental evidence and reproducibility records for a guarded Tight Inclusion CCD study. The work tests whether learned subdivision-axis choices can improve native solver runtime without changing the conservative collision predicates.

**Study outcome:** the completed Phases 4–6 do not support deploying a learned axis policy for a solver speedup on the tested held-out workloads. No trained policy reached the prespecified 10% hard-query speed-gain target. This is a bounded empirical result, not a claim that learned subdivision can never help.

## Start here

| Purpose | Read |
| --- | --- |
| Main findings | [Combined feasibility report](reports/phases-4-6.md) · [PDF](ccd-ml/feasibility.pdf) |
| Experimental design | [Frozen protocol](ccd-ml/PROTOCOL.md) |
| Understand the implementation | [Repository map and code reading guide](docs/REPOSITORY_MAP.md) |
| Numerical safeguards | [Correctness audit](ccd-p2/reports/02_numerical_correctness_audit.md) |
| Baseline policies | [Classical baselines](ccd-p2/reports/03_mathematical_baselines.md) |
| Reproduction and data availability | [Dataset sources and export scope](DATA_ACCESS.md) |

## Repository layout

The historical phase directories remain at their original paths to preserve build references and the frozen evidence.

| Path | Role |
| --- | --- |
| [ccd-ml/](ccd-ml/) | Final learned-policy experiments: native C++, Python scripts, fitted models and measurements |
| [ccd-p2/](ccd-p2/) | Guarded numerical configuration and classical baselines |
| [reports/](reports/) | Combined Phases 4–6 findings |
| [third_party/](third_party/) | Pinned upstream Tight Inclusion source |
| [ccd-final/](ccd-final/), [kit/](kit/), [independent-review/](independent-review/) | Earlier feasibility work, pilot and numerical review |
| [ccd-selection/](ccd-selection/) | Separate traversal-selection study |
| [derived/](derived/), [variant-src/](variant-src/), [noisy-src/](noisy-src/), [noisy-project/](noisy-project/), [replay-src/](replay-src/), [replay-project/](replay-project/) | Supporting historical implementation and experiment variants |

## Inspect the saved evidence

- [Runtime summary](ccd-ml/results/runtime-summary.csv) and [quality summary](ccd-ml/results/quality-summary.csv)
- [Native overhead summary](ccd-ml/results/overhead-summary.csv) and [action regret](ccd-ml/results/action-regret.csv)
- [Held-out timings](ccd-ml/results/test-times.csv), [all-depth timings](ccd-ml/results/deep-test-times.csv), and [strategy timings](ccd-ml/results/strategy-test-times.csv)
- [Frozen split IDs](ccd-ml/data/splits.csv.gz), [trained models](ccd-ml/models/) and [environment provenance](ccd-ml/provenance.json)

## Verify the export

With GitHub read access, clone the repository and run the standard-library verifier:

```bash
git clone https://github.com/Sultik03/ccd-research.git
cd ccd-research
python3 verify_export.py
```

This checks file hashes, frozen split membership, 17 model artifacts and three saved timing experiments. It does not run the solver, train models or independently reproduce scientific findings.

## Reproduce experiments

This Git snapshot is not the original full-data workspace. Large upstream input files and other excluded materials are described in [DATA_ACCESS.md](DATA_ACCESS.md); input hashes are listed in [upstream-input-checksums.json](upstream-input-checksums.json). Restore the required inputs and historical workspace layout before attempting a native rerun. Use a separate working copy because reproduction scripts can overwrite results. The archived experiment guides describe the original environment, not necessarily a turnkey build from this export.

The pinned upstream solver retains its [MIT license](third_party/Tight-Inclusion/LICENSE). Consult the upstream data terms and attribution records before sharing inputs. See [original export README](docs/ORIGINAL_EXPORT_README.md) for the original handoff text.
