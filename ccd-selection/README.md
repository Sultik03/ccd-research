# Per-query CCD strategy selection

Open report.pdf for the decision and tables. The experiment explicitly compares Tight-Inclusion BREADTH_FIRST_SEARCH and DEPTH_FIRST_SEARCH. The current public default is BUCKET_DEPTH_FIRST_SEARCH. This repository contains the selected rational data, original labels, binary64 inputs, raw native timings, exact root files, independent reference checks, deterministic selector code, plots and a complete run recipe. No ML model was trained.

## Rebuild on Linux x86-64

The reference build used GCC 14.2, CMake 3.31.6, C++17 and AVX2. Use an AVX2-capable machine with curl, git, taskset, tar and a C++ compiler. The report narrative describes the archived run. When running on a different machine, use the regenerated raw CSVs and summary tables for new timings. See provenance/environment.json and provenance/library-flags.txt for the original environment. Regeneration of the original samples needs additional disk for two public repositories; the 10,908 selected inputs are already included. For experimental timings, use a quiet CPU. The whole study can take minutes or longer depending on extreme queries. Extended jobs use a 2 GiB address-space limit and per-call watchdogs.

    python3 -m venv .venv
    . .venv/bin/activate
    python -m pip install -r requirements.txt
    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
    export MPLCONFIGDIR="$PWD/notes/mpl" XDG_CACHE_HOME="$PWD/notes/cache"
    mkdir -p notes inputs results figures provenance
    bash fetch.sh
    bash build.sh
    cmake --build build --target ccd_selector -j2
    python src/controls.py
    python src/reference.py
    python src/screen.py
    python src/timing.py
    python src/tails.py
    python src/extended.py
    python src/full_replay.py
    python src/independent.py
    python src/nyu_check.py
    python src/analyze.py
    python src/uncertainty.py
    python src/figures.py
    python src/report.py
    python src/verify.py

To reproduce the sample from upstream archives, run `bash fetch.sh data` and `python src/sample.py` before the above experiments. On the research machine the two pinned sample repositories and Eigen/spdlog downloads from the previous investigation were reused; the Tight-Inclusion pin was downloaded again and a fresh Release build was used for all measurements. Two upstream raw files were fetched again and matched the cached bytes. The original NYU handcrafted archive was downloaded independently and matched by typed, exact coordinates and label. The packaged source_row JSON records preserve all input fractions and original legacy label columns; only selected data are redistributed. Both dataset licenses are in provenance/licenses. Gzip headers and host-specific timing/build metadata can change on regeneration.

For offline verification of the archived results, leave results/ and inputs/ intact and run src/verify.py with the Python dependencies installed. SHA256SUMS covers the distributed files listed within it. Verification checks the input binary against exact rationals and counts rather than asserting that a different machine has the same timing. Long-tail membership and selector winners can change by host. The scripts use the measured preflight set for subsequent selections. The frozen protocol and the post-hoc angular sensitivity are documented separately.

## Protocol and replay

The same caller-supplied filter from Wang et al., Eq. (5), distance tolerance 1e-6, minimum separation zero, closed unit time domain, max_itr = −1 and no_zero_toi = false are used for both traversals. The filter is precomputed per query before the solver clock; its cost is measured separately. The original automatic-filter API is exercised on analytic controls. The solver sources were not patched. For false outputs, time is infinite by API convention. A true collision must have a finite time at or before the first exact root. Source bounds, reference intervals and per-query statuses are explicit. The budget watchdog is external to the solver. Timeouts and allocation failures have no returned Boolean.

The primary paired preflight first used 0.25 s and then 2 s on timeouts. Cases completed on both sides form the native repeated-timing panel. Each native process warms both strategies, loads data and prepares arrays before starting the measured loop. Query positions and the first method alternate within each pass. Ten independent shuffled passes use five for choosing the lower-median traversal, five for evaluation. Seven shuffled whole-panel batch replays measure independent throughput. Records available from only the slow-case extensions are never silently dropped. Use the full-sample tables for conclusions about the full panel.

Longer limits for unusually slow cases were an additional investigation after preflight. The two cases that initially timed out with both strategies were retried at 12 s. An external 2 GiB process-space ceiling and 30 s BFS / 45 s DFS watchdogs then applied to every initially unresolved pair. The long-case raw oracle uses the observed completion time of the available faster strategy; a censored BFS had already exceeded 2 s while DFS finished below 1 ms. When a BFS completion is missing, total BFS time is a lower bound. No finite completed BFS total is claimed for that population. For a different machine, memory may be the binding constraint sooner or another case can enter the long tail.

The complete-panel replay also measures the throughput of a post-hoc angular rule directly in C++. It sends a nonzero edge pair with squared cross product ≤ machine epsilon × product of squared edge lengths to BFS, and sends everything else to DFS. Its angle calculation counts against wall time. Choices were informed by inspection of the two cliff-edge cases. The hand_rule_inclusive method in the initial experiment was the original multi-feature heuristic. The primitive-type rule uses aggregate development timing. The timing oracle is privileged to see repeated timings of the exact same query. It is not a generalization result.

## Data and outputs

- inputs/queries.csv identifies collection, scene, primitive type, source file/local index, published label and SHA-256 of each binary geometry. inputs/source_rows.jsonl.gz contains eight integer rows per query, inputs/xyz.bin contains 24 little-endian doubles per query and inputs/vf.bin contains one primitive-type byte per query. Inputs use 0-based indexing.
- inputs/roots, provenance/root-members.csv and results/references.csv map positive scalable cases to their original WXF reference and earliest exact rational enclosure. results/independent.csv has a separate coplanarity/barycentric check and explicit unresolved statuses.
- results/screen[01].csv, retry[01].csv, long_tail.csv and extended.csv keep all external termination events. Numeric mode 0 is BFS, 1 is legacy DFS. Initial screen clocks are not the primary performance summaries. A second extension on the two hardest cases and subsequent native all-query replays check the tail influence.
- results/controls.csv and control_cases.csv preserve horizon, iteration and filter sensitivity and analytic geometry. The supplied output-tolerance slot was deliberately initialized to NaN before every call. A retained NaN reveals that legacy DFS did not write that slot.
- results/timings.csv has one row per query and repetition on the common panel. results/batches.csv, full_batches.csv and overheads.csv provide whole native pass timing. full_batches uses n × passes calls per row, full elapsed nanoseconds, and Boolean/time checksums. Each individual strategy uses exactly the same query order in a replay round.
- results/features.csv stores squared AABB gap (a distance lower bound), relative motion, squared primitive scale, initial normalized squared cross product, swept-box gap, squared length ratio, and coordinate peak. Shapes for EE use directions of the two segments. For VF they use two triangle edges. Features never use labels, returned times or traversal outcomes.
- results/per_query.csv, summary.csv, geometry_bands.csv and toi_audit.csv are the core tables. WXF references take priority when both sources are available. Raw oracle means fastest measured successful traversal ignoring unverified library contracts. Empirical exact oracle additionally requires the published Boolean and a conservative TOI wherever verified. Four BFS runtime lower bounds use only the 2 s watchdog, not a memory error as a collision result. Source-level admissibility is discussed in report.pdf.
- provenance includes source links, pinned files, input and build hashes, licenses, compiler flags and machine settings. Different compilers, timer resolutions, sample weights and CPU affinity can change runtime but cannot make an unwritten output slot reliable.

The public sample sets have different sampling mechanisms. The older simulation cohort is mostly negative; the newer frames are highly collision-enriched. An equal-query pool gives a deliberately mixed workload, not a scene-frequency estimate. A future experiment must use whole unseen scenes or trajectories and a corrected, contract-tested verifier. The current code contains no fitting of a decision tree.
