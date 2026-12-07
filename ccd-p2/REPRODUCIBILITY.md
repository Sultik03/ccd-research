# Reproduction and evidence guide

**Scope.** The two reports cover the numerical questions needed for ML subdivision and the first classical baselines. `results/claude-crosscheck.json` identifies which statements are fresh computations on Claude’s archived outputs. `results/rational-gap.txt`, `precision-deep.txt`, `bounds-recomputed.txt`, `independent-recurrence.txt`, `nyu-domain.csv`, `audit-*.csv`, `policy-*.csv`, `confirm-*.csv`, `timings.csv` and `plumbing-times.csv` contain this experiment’s new results. The older benchmark’s synthetic tstar=1 placeholders are excluded from all accuracy calculations.

## Inspect the package

Read `reports/02_numerical_correctness_audit.md` and `reports/03_mathematical_baselines.md`. Key tables are `results/audit-summary.csv`, `policies-summary.csv`, `time-summary.csv`, `confirm-quality.csv` and `confirm-time-summary.csv`. Durations in the raw timing files are nanoseconds. Round 0 is the warm-up. Baseline counter fields in original, uninstrumented native rows are inactive. Use policy 6 for its validated counts. `axis_depth` is the maximum exponent of any one parameter, distinct from total path length. Output comparisons ignore solver fields on rejected rows; hit = −1 denotes a rejected query. The scene-level filter is interpreted only for the NYU group, where its component bounds come from the full VF archives.

Inputs are frozen in `data/input.bin` (28 little-endian doubles per row: 24 endpoint coordinates, distance tolerance, three scene bounds). `data/metadata.csv` contains original labels, exact-source root intervals when available, geometry hashes, row IDs and groups. The Phase 1 dataset and contact-at-zero checks are inherited by identifier. The six archive hashes are in `provenance/nyu-archives.csv`. Claude's original ZIP is retained unchanged under `reference/`.

## Replay

Use Linux x86-64 with AVX2, GCC, Git, CMake 3.18 or newer, curl, tar, objdump, taskset, GMP development headers and Python 3.12 with NumPy 2.3.5 and pandas 2.2.3. Work in a fresh extracted copy so reruns preserve archived measurements. Run:

```bash
sha256sum -c SHA256SUMS
bash scripts/replay.sh
```

The driver fetches pinned solver/dependencies and builds the original and patched library objects. The rational API check uses Claude’s documented link-only template specialization. The native Phase 2 runner enforces the arithmetic domain and uses the public VF API. Upstream sources and predicates remain unedited in the source checkout; `scripts/patch.py` edits a separate build copy. Optional full-archive geometry rescan uses `src/envelope.cpp` compiled against the baseline library plus GMP, then `python3 scripts/envelope.py ARCHIVE_DIR build/envelope results/nyu-domain.csv`. It expects the six original scene archive filenames under ARCHIVE_DIR. This expensive pass is independent of replaying the already-frozen sample.

**Sampling and timing.** Seed 20261206 picks the pilot from the original Phase 1 rows, without selecting for success. The confirmation uses all remaining main/older row IDs. Timing seeds are 1460612, 1670612 and 176206. Input is resident before the clock. Every batch warms 32 calls and the first complete round is discarded. Confirmation batch times are summed over scenes within repeat. The same-action control uses mixed-scene batches in a separate paired run. These are single-host repeat ranges. Per-query preprocessing, caller integration, and simulation-wide timings were outside this experiment.

**Reference and tests.** The rational wrapper uses a fixed tolerance, recomputes an error value with the EE constant on VF, and ignores that value and minimum separation in the zero-box test. The rational finder also has different ordering and stopping rules. Exact NYU WXF intervals, directly checked initial contacts, analytical fixtures and published Booleans each keep their distinct roles. The exact certificate in `scripts/separation.py` proves a strict lower distance above the stated threshold when one coordinate separates the point and triangle swept ranges in each of eight equal time slabs. An inconclusive certificate is left unresolved. The direction of separation may differ by slab.

**Baselines.** B1 ranks eligible widths. B2 ranks the maximum across residual coordinates of the range of the four parallel edge differences. B3 uses their maximum absolute value. Each difference already includes the axis width. B4 tries eligible children using the original simplex and residual tests. B5 uses exact dyadic edge midpoints in real arithmetic and rounded parent-corner averages in its ranking, with the original simplex checks. Both prefer the original axis on ties and evaluate the remaining axes cyclically. B6 runs the original decision with caching and dispatch. Invalid scores and all-zero Hansen scores fall back to the original axis. The observation build checks B4 versus B5 at identical live nodes, including all eligible axes. The time build removes all counters and comparison probes. Unit tests cover corner indexing, known midpoint hulls, unequal widths, eligibility, smear/Hansen values, ties and invalid values. Native fixtures check exact-contact preservation; B0/B6 comparisons check public outputs field by field.

Pinned solver revision [6f84001a](https://github.com/Continuous-Collision-Detection/Tight-Inclusion/tree/6f84001a790a9d3362b7c13d410037140d83fa2c). [NYU VF archives](https://archive.nyu.edu/handle/2451/74508) · [Wang et al.](https://doi.org/10.1145/3460775)

For the optional six-archive scan after the standalone build:

```bash
g++ -std=c++17 -O3 -DNDEBUG -mavx2 -Isrc -Ideps/Tight-Inclusion/src -Ideps/eigen-3.4.0 src/envelope.cpp build/baseref/ti/libtight_inclusion.a build/baseref/spdlog/libspdlog.a -lgmpxx -lgmp -pthread -o build/envelope
python3 scripts/envelope.py /path/to/six/archives build/envelope results/nyu-domain.csv
```

Input preparation can also be inspected in `scripts/data.py`. It reads the historical Phase 1 folder layout, the regenerated NYU scene maxima and Claude's fixtures. The packaged binary input means this historical layout is unnecessary for the native replay. Full input metadata is preserved for checking the preparation independently.
