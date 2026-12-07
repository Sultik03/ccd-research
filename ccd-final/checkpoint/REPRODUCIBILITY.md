# Reproduce the checkpoint

Use a clean Linux x86-64 workspace, an AVX2-capable CPU, GCC with C++17, CMake, Git, curl, gzip, tar, GNU binutils, taskset, GMP development headers and Python 3.12. Matching Python packages are in `legacy/requirements.txt`. Python 3.12 supports the hash APIs used by the historical dataset auditor. Set `PATH` to the selected CMake installation. Preserve raw reference and measured results as separate directories. Approximately 2.32 GB of the six compressed source archives plus working disk and network access are needed for full regeneration.

## Official numerical reproduction only

From the package directory, in a writable working environment:

```bash
p=$(pwd)
w=$(mktemp -d)
(cd "$p/methodology" && sha256sum -c SHA256SUMS.txt)
CPM_SOURCE_CACHE="$w/cpm" bash "$p/methodology/build_and_run.sh" "$w/official"
mkdir -p "$w/observed"
cp "$w"/official/out/{cex,fixture_scale,errsim_seed1_N20000,midpoint_check,vf_error_poly}.txt "$w/observed/"
python3 "$p/scripts/check_numerics.py" "$w/official/build" "$w/observed"
cat "$w/observed/comparison.csv"
```

The original wrapper names its one-object FMA output `fma_check.txt`; in the supplied ZIP the one-line reference is `fma_check_clean_build.txt`. The multi-object reference is a different file. The auxiliary `scripts/numerical.sh` accepts a clean writable pinned Tight-Inclusion clone, Eigen and spdlog source directories, and fresh build and output directories, for a standalone local-dependency run. It requires no CPM fetch. The source checkout must be writable because upstream generates `config.hpp` there.

## Full reproduction

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -m pip install -r legacy/requirements.txt
bash scripts/reproduce.sh /absolute/path/to/new-workspace
```

The driver independently recreates data, native policy variants, counts, oracle choices and teacher tapes. The legacy source generator only recreates historical experimental binaries. It never changes the source checkout's tracked CCD predicates. This checkpoint ran the full census twice, first with the archived binary and then with its independent rebuild, which had the same executable SHA-256. The native sample and timers were rebuilt. The full driver uses rebuilt executables. All scientific rows of the complete census were compared as a decompressed stream. To compare with an existing historical results directory, add `--previous /path/to/prior/results` to `scripts/summarize.py`.

To inspect the delivered data without downloading NYU, read `processed/summary.json`, `processed/census-by-scene.csv`, `processed/toi-quality.csv`, and `raw/numerical/comparison.csv`. Full archival census rows are in `raw/legacy/census.csv.gz`. To regenerate the included figures in place, run `python3 scripts/figures.py`. The full driver also writes fresh figures into the new workspace. Use the plotting arguments `--numerical`, `--processed` and `--output` to select different input and output directories. Full raw timings contain warm-up round 0. The analysis discards it for time ratios. Run the offline evidence check with `python3 scripts/verify.py`. Verify the delivered package with `sha256sum -c SHA256SUMS` from its root.

## Sources

- Official solver and pinned release source. [Tight-Inclusion revision](https://github.com/Continuous-Collision-Detection/Tight-Inclusion/tree/6f84001a790a9d3362b7c13d410037140d83fa2c)
- Published floating-point error filter, equation 5, and scene-level implementation discussion. [Wang et al., ACM Transactions on Graphics, 2021](https://doi.org/10.1145/3460775)
- Benchmark project and data identifiers. [CCD project](https://continuous-collision-detection.github.io/) · [NYU collection](https://archive.nyu.edu/handle/2451/61518) · [NYU six-scene archive record](https://archive.nyu.edu/handle/2451/74508)
- Legacy simulation and handcrafted queries. [Sample-Queries revision](https://github.com/Continuous-Collision-Detection/Sample-Queries/tree/a744562c7a842e9eee033fcea290e75a4a8e7b4e)
