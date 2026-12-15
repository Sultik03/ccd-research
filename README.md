# CCD subdivision policy experiments

This project studies whether choosing subdivision axes using learned policies can reduce the runtime of the Tight Inclusion vertex-face continuous collision detection (CCD) solver. The collision predicate and stopping rules are unchanged.

## Main result

The tested learned policies did not demonstrate a reliable runtime improvement. The validation-selected early tree had median runtime ratios of 0.993 on the full test workload and 0.987 on hard queries, relative to the matched default (B6). These differences were within run-to-run variability. All-depth learned policies increased runtime. No trained policy met the prespecified 10% hard-query improvement target.

See [the experiment report](reports/phases-4-6.md) for paired timings, output quality and limitations.

## Project layout

| Directory | Purpose |
| --- | --- |
| [ccd-p2/](ccd-p2/) | Numerical checks and classical subdivision policies |
| [ccd-ml/](ccd-ml/) | Training, native inference and learned-policy experiments |
| [reports/](reports/) | Main findings |
| [third_party/Tight-Inclusion/](third_party/Tight-Inclusion/) | Pinned upstream solver (MIT license) |

Earlier experiments, source variants, audits and their evidence are retained in the remaining directories. See [CODE_MAP.md](CODE_MAP.md) for a reading order and an inventory of these directories.

## Inspect the saved results

```bash
git clone https://github.com/Sultik03/ccd-research.git
cd ccd-research
python3 verify_export.py
```

The verifier uses the Python standard library. It checks recorded file hashes, split membership, fitted-model artifacts and timing-round completeness. It does not rerun or certify the experiments.

The exported split contains 19,233 queries: 10,240 training, 2,849 validation and 6,144 test. Hard queries are the most expensive baseline decile within each scene.

- [Experiment protocol](ccd-ml/PROTOCOL.md)
- [Runtime results](ccd-ml/results/runtime-summary.csv)
- [Output-quality results](ccd-ml/results/quality-summary.csv)
- [Data access and restoration](DATA_ACCESS.md)

## Reproduction and scope

This repository is a partial-data research archive. The original coordinate matrices, per-query reference data and some build inputs are not included. Historical reproduction guides refer to the original workspace and cannot be run as written on a fresh clone. See DATA_ACCESS.md for upstream sources, input checksums and restoration notes.

The experiments use guarded binary64 arithmetic, a distance tolerance of 1e-6 and zero minimum separation. Results are limited to the tested vertex-face workloads and host. They do not establish a general collision-safety guarantee or a simulation-wide speedup.

Upstream attribution and historical research records are retained in their original locations.
