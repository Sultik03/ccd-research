# Environment (Claude review, checkpoint A/B, 2026-12-06)

Raw capture: `results/environment_raw.txt`.

| Item | Value |
|---|---|
| Host | Cloud container, Linux 6.18.44 x86_64, KVM guest, 4 vCPU, 16 GB RAM |
| CPU | Intel Xeon Processor @ 2.30 GHz (AVX2, FMA, AVX-512 present) |
| Archive's recorded CPU | Intel Xeon Processor @ **2.10 GHz** (VERSIONS.txt), so a different host from the one that made the archive |
| Compiler | g++ 13.3.0 (Ubuntu 13.3.0-6ubuntu2~24.04.1), same as archive; clang++ 18.1.3 used only for the FMA check |
| CMake / Python / glibc | 3.28.3 / 3.13.18 (stdlib only) / 2.39 |
| GMP | libgmp-dev 2:6.3.0+dfsg-2ubuntu6.1 (installed by me; needed only for the rational build) |
| Tight Inclusion | `6f84001a790a9d3362b7c13d410037140d83fa2c` (tag `v1.1.0`; also upstream `main`/HEAD on 2026-12-06, checked with `git ls-remote`) |
| Eigen / spdlog | 3.4.0 / 1.11.0 (CPM, same cache hashes as archive VERSIONS.txt) |
| rational-cpp | `1e91438315389db5987732f464c36614b31bcadf` (pinned by TI's `cmake/recipes/rational_cpp.cmake`) |
| CCD Sample-Queries | `4d6cce33477d8d5c666c31c8ea23e1aea97be371` (pinned by CCD-Query-IO `efca80c`) |
| Library flags (Release) | `-O3 -DNDEBUG -march=native -mavx2 -mno-avx512f -mno-avx512pf -mno-avx512er -mno-avx512cd -std=c++17 -fPIC …` (upstream CMake defaults; identical to archive) |
| Harness flags | `-O3 -std=c++17 -DNDEBUG -DNOMINMAX -DSPDLOG_COMPILED_LIB` (same as archive's cex build) |
| UBSan builds | `-O1 -g -fsanitize=undefined`, with and without `-DNDEBUG` |
| Threads | Single-threaded everywhere. No timing results are claimed at this checkpoint. |

## Network limits
**Update 2026-12-06, after user approval:** `archive.nyu.edu`, `arxiv.org` and `continuous-collision-detection.github.io` were added to the Default environment's allowed hosts. All three now return HTTP 200. Original state:

- **Reachable:** github.com over git.
- **Blocked** by the environment's proxy (HTTP 000/403 or DNS failure): arxiv.org, dl.acm.org, archive.nyu.edu,
  continuous-collision-detection.github.io, huggingface.co. So I could not read Wang et al. (2021), and I
  could not download the NYU/Belgrod TOI dataset.

## Working layout (nothing upstream was modified)
- `/home/user/work/archive/` holds the extracted zip; `bundle_ro/` is a read-only copy that was executed.
- `/home/user/work/repro1/` is the archive's own `build_and_run.sh` run, plus a rational build (`build_rational/`).
- `/home/user/work/repro2/` is a clean from-scratch run of `scripts/run_all.sh`, used to confirm that my results are deterministic.
- `/home/user/claude_review/` holds the review deliverables. It is a local git repo on branch `claude/review-phaseAB`; nothing has been pushed.
