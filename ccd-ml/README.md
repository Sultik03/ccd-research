# Cost-sensitive subdivision in conservative continuous collision detection

> Archive note: this GitHub export is not the full ZIP described below. The raw cohort, packed inputs, and some build dependencies are absent. Start with the [root README](../README.md) and [data access notes](../DATA_ACCESS.md). Use `python3 verify_export.py` from the repository root to inspect the saved export. The historical commands below require restoration of the original workspace.

Start with `feasibility.pdf`. Its recommendation is NO-GO for a learned runtime-speedup claim under the tested configuration. Read `PROTOCOL.md` for the main design and the separately registered all-depth and strategy-selector extensions. See `reports/04_dataset_audit.md`, `05_optimization_headroom.md` and `06_machine_learning_results.md` inside the reports directory.

## Verify and reproduce

The ZIP contains the benchmark rows used by every experiment, all fitted parameters and recorded trials. Python 3.12 can verify the archived outcomes without external Python packages. From the extracted root:

```bash
sha256sum --quiet -c SHA256SUMS
python3 ccd-ml/scripts/verify.py
```

For native reproduction use Linux x86-64 with AVX2, GCC/G++ with C++17, CMake 3.18+, GNU Make, Git, bash, tar, objdump, taskset, DejaVu fonts and the Python dependencies in `ccd-ml/requirements.txt`. The pinned native sources, headers and Eigen archive are bundled. For a fast clean build using the saved trained models:

```bash
python3 -m venv ../ccd-env
source ../ccd-env/bin/activate
python3 -m pip install -r ccd-ml/requirements.txt
bash ccd-ml/scripts/reproduce.sh --build-only
```

For a full run use another clean extracted copy and run `bash ccd-ml/scripts/reproduce.sh`. It fits the candidates, selects on validation scenes, measures actual native solver runtime and regenerates the tables. Work in a copy because the full driver writes new results. Host timing noise can change validation winners, raw runtimes and the interpretation of small differences. The PDF includes the discussion of the archived experiment. Check the fresh CSVs and selections when interpreting a different run.

## Evidence map

| Location | Contents |
|---|---|
| `data/enrollment.csv.gz`, `data/cohort.csv.gz` | Geometry and scene grouping, enrollment, split, row ID, source, scale, label, exact reference interval, separate negative certificate, baseline work, hard decile and sample masks. |
| `../ccd-p2/data/`, `../ccd-p2/results/` | Frozen 28-double row format, source metadata and upstream numerical, separation and count evidence needed for this study. Coordinate and root provenance are documented in the Phase 2 guide. |
| `models/`, `models/deep/`, `models/strategy/` | Every fitted model and the validation selections. The text format stores family, active feature count, advantage threshold, tree size, and coefficients or node tests and leaf scores. The runtime reads the model before benchmarking. |
| `src/learning.hpp`, `src/experiment.cpp`, `scripts/*build*`, `scripts/generate.py` | Native features, argmin over eligible actions, tie and advantage fallback, trace/label collection, timing and guarded policy hooks. Source generation edits separate build copies. |
| `results/*states*.csv.gz`, `results/action-regret.csv`, `results/training.csv` | Base, mask, smear, analytical and direct teacher, live features, full completion costs and outcome of each alternative, one-step action regret and fit times. Test states were used only to evaluate fitted models. The all-depth action set also applies the balance constraint. |
| `results/oracle-times.csv.gz`, `oracle-summary.csv`, `tape-times.csv`, `replay-summary.csv` under results | Per-query repeated timings, cross-round and same-round portfolio/first-split estimates, decision-tape lengths and paired runtimes. |
| `results/*detail.csv*`, `*times.csv*`, `*safety.csv`, `*micro.csv` | Individual solve output, instrumentation, warmed batch timings, positive/negative accuracy and isolated native overhead. Round 0 is warm-up. Durations in raw timing files are ns. Divide batch time by loops before pooling. |
| `results/runtime-summary.csv`, `quality-summary.csv`, `query-runtime-quantiles.csv`, `overhead-summary.csv`, `challenge-summary.csv` under results | Per-scene and pooled comparisons, exact-contact lead, certified negatives, query time tails, measured feature and inference costs, admission and diagnostic fixtures. |
| `provenance.json`, `figures/` | Compiler, CPU, dependency versions, original binary hashes, timing affinity and the standalone comparison figure. |

B0 is pristine, B3 maximum smear, B4 explicit child lookahead, B5 analytical lookahead and B6 the original axis decision through the matched dispatch. Native counters in the B0 object are disabled. Use the output-matched B6 for baseline counts. The dispatch-only and features-only controls belong to their respective executables. The phase comparison uses B6 selected on the original validation criterion and also reports B0 and each tested fixed method.

Training balances scenes, uses square-root baseline work capped at the training 95th percentile, and regresses per-action log(test count / best eligible count) clipped to 4. Ineligible targets receive 4 and are masked at prediction. Training metadata and costs are never features. The model falls back to the original eligible split whenever its predicted advantage does not exceed the selected threshold. The aggregation target uses the learned prefix through the sampled event and the default suffix after the forced split. Raw fit times exclude counterfactual collection.

Oracle quality flags can use hindsight. An oracle row uses per-query repeated microbatch medians; deployment uses independently shuffled whole queries and warmed process-local batches. These estimands and the single-host budgets are reported separately. The research measures CCD query time. A simulation-wide or new-scene speedup remains unverified.
