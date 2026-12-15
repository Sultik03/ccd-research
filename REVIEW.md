# Reviewer guide

This is an archive of experiments on subdivision policies for conservative vertex-face continuous collision detection (CCD). The tested learned policies did not meet the prespecified runtime target. No solver, model, timing record or scientific report was changed during preparation of this guide.

## 1. Check the saved evidence

From the repository root, with Python 3 and Git access:

```bash
python3 verify_export.py
python3 review/check_runtime.py
```

The first command checks the recorded SHA-256 manifest, partition counts, separation of recorded scene and geometry identifiers, the presence of model artifacts and timing-round completeness. The second independently recalculates the saved runtime summary from the three raw timing tables. Both commands use only the Python standard library, do not download data and do not write results.

A successful check establishes internal consistency of the saved export, not that the solver was run independently or that the reported ground truth is correct.

## 2. Locate the research evidence

| Question | File |
| --- | --- |
| What was the question and what was found? | [Combined report](reports/phases-4-6.md) |
| What was fixed before evaluation? | [Protocol](ccd-ml/PROTOCOL.md) |
| Which arithmetic restrictions apply? | [Numerical audit](ccd-p2/reports/02_numerical_correctness_audit.md), [guard implementation](ccd-p2/src/domain.hpp) |
| Which classical policies were compared? | [Baseline report](ccd-p2/reports/03_mathematical_baselines.md), [policy implementation](ccd-p2/src/policies.hpp) |
| Which samples belong to which split? | [Frozen split identifiers](ccd-ml/data/splits.csv.gz), [data access](DATA_ACCESS.md) |
| How were models trained and selected? | [Training](ccd-ml/scripts/fit.py), [early validation ranking](ccd-ml/results/validation-ranking.csv), [all-depth ranking](ccd-ml/results/deep-validation-ranking.csv), [strategy ranking](ccd-ml/results/strategy-validation-ranking.csv) |
| How does native inference work? | [Model and features](ccd-ml/src/learning.hpp), [benchmark driver](ccd-ml/src/experiment.cpp), [models](ccd-ml/models/) |
| Where are the raw timing trials? | [Early](ccd-ml/results/test-times.csv), [all-depth](ccd-ml/results/deep-test-times.csv), [strategy](ccd-ml/results/strategy-test-times.csv) |
| Where are the summarized results? | [Runtime](ccd-ml/results/runtime-summary.csv), [output quality](ccd-ml/results/quality-summary.csv), [native inference overhead](ccd-ml/results/overhead-summary.csv) |
| Which hardware and dependencies were used? | [Environment](ccd-ml/provenance.json), [Python dependencies](ccd-ml/requirements.txt) |
| Where is upstream attribution? | [Data sources and license notes](DATA_ACCESS.md), [pinned solver](third_party/Tight-Inclusion/) |

The earlier pilot, replication, audits and traversal experiments remain in their original directories. They are historical evidence rather than the primary entry point.

## 3. Read the main comparison

The full test panel contains 6,144 queries across golf-ball, puffer-ball and rod-twist. The hard panel consists of 615 queries (205 per scene), selected by the original solver's work count. The original protocol defines a 10% hard-query improvement, at most 2% full-workload slowdown and correctness/output-quality conditions.

The table reports median paired runtime ratios relative to each experiment's same-action control (B6). Values below one are faster.

| Selected policy | Experiment | Saved method ID | Full | Hard |
| --- | --- | --- | ---: | ---: |
| Early ridge | early | linear-7-gate | 1.006 | 0.993 |
| Early tree | early | tree-10-gate | 0.993 | 0.987 |
| All-depth ridge | deep | linear-gate | 1.274 | 1.271 |
| All-depth tree | deep | tree-gate | 1.079 | 1.093 |
| Strategy tree | strategy | strategy-gate | 0.984 | 0.999 |

For each method, scene and subset, divide nanoseconds by the repeat count, discard warm-up round 0, then compute paired ratios on rounds 1 through 7. Pooled results sum normalized scene times within each round before forming ratios. Do not divide two independent medians to obtain the paired ratio. The repeat range describes the recorded host variability, not a population confidence interval.

The early tree hard-query ratio ranges from 0.951 to 1.048. None of the selected learned policies reaches 0.900. The quality summary records zero missed known positives in these panels, but this is empirical evidence, not a proof for unrestricted inputs. The all-depth linear policy also worsened some time-of-impact estimates.

## 4. Independent rerun: prerequisites and limitations

A fresh clone is sufficient for checking the saved timing aggregation, not for executing the entire experiment. The export intentionally omits original coordinates, some reference labels/root intervals and build inputs. In particular:

- `ccd-p2/data/input.bin` and `ccd-p2/data/metadata.csv`
- `ccd-ml/data/cohort.csv.gz` and `ccd-ml/data/enrollment.csv.gz`
- Original scene archives and the historical dependency restoration layout.

See [input hashes](upstream-input-checksums.json), [data sources](DATA_ACCESS.md), [Phase 2 reproduction guide](ccd-p2/REPRODUCIBILITY.md) and [historical Phase 4–6 driver](ccd-ml/scripts/reproduce.sh). Obtain the original inputs only under their applicable access and redistribution terms. Restore the original workspace in a separate copy; the archived driver writes results. The historical restoration procedure is not a tested one-command procedure for this GitHub export.

The original timing environment was a Linux x86-64 virtual host using GCC 14.2.0 and Python 3.12.14. Machine-level timing comparisons may change on other hardware. The study covers guarded binary64 vertex-face queries, zero minimum separation, a unit timestep and distance tolerance of 1e-6; it is not evidence for arbitrary CCD configurations or complete simulation speed.

## 5. Before sharing

The repository is a private research archive. The authors should arrange reviewer access under the venue's review rules, check data and code redistribution permissions, provide the missing reproduction inputs through an authorized route if needed, and confirm any required disclosure of tool assistance. Historical attribution has been retained. No license for the research team's own code is asserted by this guide.
