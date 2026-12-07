# Feasibility of learned subdivision for Tight Inclusion

The eight-page report records the GO / NO-GO decision, a full census of the six NYU vertex–face archives, repeated CPU timings, counterfactual split experiments, reference checks and a numerical counterexample. The archived results are sufficient to inspect the findings without downloading the benchmarks.

## Inspect the evidence

- `src/contact_reproducer.cpp` calls the unmodified public API on a dyadic contact with exact TOI 0.5. `results/contact_standalone.csv` contains the two actual returns.
- `protocol.txt` records the original acceptance criteria and sampling plan. Later sensitivity experiments are identified in the report.
- `results/census.csv.gz` has one row per NYU VF query. `results/census_summary.csv` summarizes costs by scene. The census uses isolated work counters. Raw timings are available for the benchmark samples.
- `results/archives.csv`, `frames.csv`, `root_archives.csv`, `sample_overlap.csv` and `legacy.csv` record exact source hashes and counts. `results/queries.csv` maps comparative row numbers, starting at zero, to scene, numeric frame or legacy filename, zero-based query index, geometry hash, and published label. The sources store eight rows in the order p,A,B,C at the initial and final time.
- `original_base.csv` and `original_bfs.csv` contain unmodified single-call timing and return values. `count_*.csv` contain instrumented traversals. Zero counter columns in files from uninstrumented binaries are placeholders. Use `count_base.csv` for work. “nodes” counts main enclosure tests, “splits” counts actual subdivisions, “probes” counts the extra prospective child enclosures, “depth” counts path bisections, and “queue” counts the largest pending frontier including the box about to be tested. 
- `results/batches.csv` contains timed batch totals in ns, exact group and method, repeat, hit count and TOI checksum. Round zero is warm-up. The ratios in `timing_summary.csv` are medians of paired ratios. Dividing separately reported medians may yield different values. `orig` or `original` is the pristine build. `policy/base` also traverses with the original decision in the policy binary.
- `rt`, `ru` and `rv` force one legal axis at the root and use scaled width everywhere else. The original choice is used when the named axis is ineligible. `time2` doubles the time score, and `space2` doubles both spatial scores. `look` counts surviving legal children, breaking ties in favor of the original axis. `bound` also solves a relaxed five-level decision problem at the root, without altering ordinary traversal.
- `portfolio_actions.csv` reports the cheapest complete traversal among base, time2 and space2, with two output-matching constraints. `portfolio_times.csv` measures table-driven dispatch for the Boolean-matching choice. It is an offline oracle. 
- `replay_*.csv` contains separately compiled timing controls, exact replay and replay with a dummy 6-feature linear classifier. Mode 0 uses baseline geometry, 1 reads the teacher tape and 2 reads the tape and computes a linear score. Replays must consume exactly the recorded choices and match all three returned values. The noisy teacher re-evaluates choices on its actual visited states. The tapes cannot be produced in advance for a new query. `micro.csv` times a comparison loop, inference on ready features, and inference with scaled-width feature formation in modes 0, 1, and 2 respectively.
- `times_reference.csv` stores independent rational isolating intervals for published WXF time expressions. The 23 rows with a head named First are covered by `fallback_exact.csv`. `exact_spot.csv` uses an independent coplanarity and barycentric solver; its one persistent-coplanarity entry is resolved in the fallback file. `toi_summary.csv` compares references to exact dyadic representations of the reported doubles. “Lead” is reference time minus solver lower bound. `pilot_ee.json` gives exact polynomial coefficients. `root_scores.csv` contains an independent one-step check on real query roots; −1 is an ineligible action. It has no Extra Trees result.
- `paper_*.csv`, `cap8_*.csv`, `corner_*.csv` and `scales.csv` isolate error-filter, budget and scaling effects. `other_*.csv` files are separate from the primary NYU population. See `secondary_batches.csv` for 16 shuffled passes per timing block on the older four-scene sample.
- `figures/` contains PNG and vector PDF versions of each plotted figure. `provenance/` contains the original compile commands, environment, immutable archive checksums and source URLs. `vendor/` contains a Git archive of the exact upstream solver with its MIT license.
- `MANIFEST.sha256` covers the packaged material. Run `sha256sum -c MANIFEST.sha256` from the extracted directory.

## Reproduce the counterexample alone

The experiment was built on Linux x86-64 with AVX2, GCC 14.2, GNU make, CMake 3.31.6, Eigen 3.4.0 and spdlog 1.11.0. A system that already links Tight Inclusion at the pinned version can compile the single C++ file directly. The following commands use the bundled snapshot and fetch only the two build dependencies. Run in Bash from the extracted package.

```bash
kit=$(pwd)
mkdir -p /tmp/tight-inclusion-contact
cd /tmp/tight-inclusion-contact
tar xzf "$kit/vendor/Tight-Inclusion-6f84001.tar.gz"
curl -fLsS https://gitlab.com/libeigen/eigen/-/archive/3.4.0/eigen-3.4.0.tar.gz -o eigen.tar.gz
echo '8586084f71f9bde545ee7fa6d00288b264a2b7ac3607b974e54d13e7162c1c72  eigen.tar.gz' | sha256sum -c
tar xzf eigen.tar.gz
git clone --depth 1 --branch v1.11.0 https://github.com/gabime/spdlog.git spdlog
test "$(git -C spdlog rev-parse HEAD)" = ad0e89cbfb4d0c1ce4d097e134eb7be67baebb36
cmake -S "$kit" -B build -DCMAKE_BUILD_TYPE=Release -DEXPERIMENT=ORIGINAL \
  -DTI_SRC="$PWD/Tight-Inclusion" -DEIGEN_SRC="$PWD/eigen-3.4.0" -DSPDLOG_SRC="$PWD/spdlog"
cmake --build build --target tight_inclusion -j2
g++ -std=c++17 -O3 -DNDEBUG -mavx2 -ITight-Inclusion/src -Ieigen-3.4.0 \
  "$kit/src/contact_reproducer.cpp" build/ti/libtight_inclusion.a build/spdlog/libspdlog.a \
  -pthread -o contact-reproducer
./contact-reproducer
```

Expected output at the tested revision and build settings is `auto,0,inf,...` and `paper,1,0.49951171875,...`. The analytical exact time is 0.5. The reported automatic-filter miss is an upstream result.

## Repeat the full study

Use a fresh extracted package for a new run. The scripts write replacement results and figures next to their source. Work trees, downloads, binaries and working data are created under the current working directory. Allow at least 5 GB of available storage. The archive downloads total 2.32 GB, plus the GitHub samples and dependencies.

Native requirements include a C++17 compiler with AVX2 support, CMake, GNU make, GMP development headers and libraries, git, curl, GNU tar, gzip, Linux taskset and DejaVu Sans fonts. Use Python 3.12 in a virtual environment with `requirements.txt`. Python's WXF deserializer runs locally. A Mathematica installation or account is unnecessary.

```bash
kit=$(pwd)
mkdir -p /tmp/tight-inclusion-study
cd /tmp/tight-inclusion-study
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r "$kit/requirements.txt"
export MPLCONFIGDIR="$PWD/mpl-cache"
export XDG_CACHE_HOME="$PWD/xdg-cache"
bash "$kit/run.sh"
```

The study script fetches and verifies pinned inputs, produces three initial builds, regenerates coordinate and label audits, runs all comparisons, checks invariants, and renders the figures and report. The private compiler wrapper uses the official Tight Inclusion library target, with Eigen and spdlog supplied at the upstream dependency versions. The unmodified library has no experimental decision logic. The default method comes from the pinned API signature. The heap-based BFS comparator is selected explicitly. Re-run timing on a quiet host for machine-specific performance. Counts are deterministic at the pinned settings; reported wall-clock thresholds can be sensitive to compiler and hardware.

To inspect or regenerate figures from the shipped measurements, run `python figures.py` and `python report.py` from the package. The report narrative records the original observed run. Its timing prose should be updated explicitly if publishing new measurements on different hardware.

## Source and data provenance

- Official implementation, MIT. https://github.com/Continuous-Collision-Detection/Tight-Inclusion/tree/6f84001a790a9d3362b7c13d410037140d83fa2c
- Full six-scene query and TOI data. NYU lists rights reserved unless otherwise indicated. Fetch scripts retrieve the raw data from the archive. https://archive.nyu.edu/handle/2451/74508
- Scalable CCD sample and schema, Apache-2.0. https://github.com/Continuous-Collision-Detection/Sample-Scalable-CCD-Data/tree/d1de594b017d98b37be67f02f74e541e74804109
- Older query samples, MIT. https://github.com/Continuous-Collision-Detection/Sample-Queries/tree/a744562c7a842e9eee033fcea290e75a4a8e7b4e
- Wang et al. (2021). https://doi.org/10.1145/3460775
- Belgrod et al. (v5). https://arxiv.org/abs/2112.06300v5
