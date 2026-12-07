# CCD methodology reproducibility bundle (6 Dec 2026)

Companion to the doc "CCD methodology: three mathematical questions"
(https://claude.ai/artifact/7azVWqBkbZeJBmp3UzFW2C). Exact versions are in VERSIONS.txt.

## One command
    bash build_and_run.sh /path/to/workdir
This fetches Tight Inclusion at commit 6f84001a790a9d3362b7c13d410037140d83fa2c, builds the library
(Release, upstream CMake defaults), compiles cex.cpp against it, runs every script, and writes
outputs to <workdir>/out/. A clean run on 6 Dec 2026 reproduced every file in outputs/ exactly.
Needs: git, cmake >= 3.18, GCC/Clang with C++17, python3 >= 3.8 (stdlib only), objdump, internet for CPM.

## Files
| File | What it does | Raw output |
| --- | --- | --- |
| cex.cpp | Dec 3 fixture (contact exactly at t=1/2) scaled by 2^k, run through the public vertexFaceCCD API with three err settings: automatic (err=-1 -> min(M,1)^3), paper Eq. 5 c*max(M,1)^3, and linear 50u*M + 2^-1000. Distance tolerance 1e-6*2^k, t_max=1, max_itr=1e6, default bucket DFS. Columns: hit(0/1), TOI. | outputs/cex.txt |
| fixture_scale.py | Same fixture, root-box x-axis exclusion test only, pure Python binary64 with the avx.cpp operation order. Shows why each filter prunes or keeps. | outputs/fixture_scale.txt |
| errsim.py | Random and adversarial corner evaluations (20,000 VF + 20,000 EE, seed 1) compared with exact rationals; reports max |F^-F|/(u*M). Args: seed N. | outputs/errsim_seed1_N20000.txt |
| midpoint_check.py | 3,000 random VF boxes: child corner value at a split midpoint = mean of the parent edge endpoints (exact), and float gap vs direct evaluation. Imports errsim.py. | outputs/midpoint_check.txt |
| vf_error_poly.py | Running forward-error bound with all powers of u for VF and EE (matches ChatGPT's independent VF polynomial). | outputs/vf_error_poly.txt |
| build_and_run.sh | Everything above, from scratch. | <workdir>/out/ |
| outputs/fma_check.txt | FMA instruction counts per object file (corner evaluation lives in avx.cpp.o). | |

## Notes for reproduction
- u = 2^-53. Paper constants: VF 6.661338147750939e-15 = 60u, EE 6.217248937900877e-15 = 56u.
- Fixture: triangle A=(s,0,0), B=(-d,0,0), C=(s,s,0) stationary; point from (-d,0,-s) to (-d,0,s);
  s=2^-10*2^k, d=2^-65*2^k. Every coordinate is exactly representable; the contact (point = B at t=1/2) is exact.
- The 50u linear bound in cex.cpp is a test value, not a recommendation; use 64u until proven.
- Python scripts must run with `python3 -I` (isolated mode).
- The FMA check is per build. Re-run it for any other compiler, flags, or LTO build.
