# Research log (Claude review)

## 2026-12-06 — Checkpoint A/B (reproduction and mathematical verification)
- 08:30 Inspected the workspace: only the 4 uploads; no repo, no Codex work, no dossier. Read the brief, the critical review and the methodology PDF in full.
- 08:31 Verified the zip (CRC test plus 15/15 SHA256SUMS). Extracted it to `work/archive`.
- 08:33 `git ls-remote`: upstream HEAD = pinned 6f84001a = v1.1.0.
- 08:34 Ran the archive's `build_and_run.sh` unmodified from a read-only copy. All outputs byte-identical.
- 08:35 Source audit of filter, corner evaluation, split rule, bucket-DFS, NumCCD, rational path. Found that the rational path ignores err and ms.
- 08:36 arXiv and NYU unreachable (proxy). Web-fetch agent also failed. Paper Eq. 5 remains unverified.
- 08:37 Wrote `tests/filter_harness.cpp` and `scripts/gen_queries.py` (seed 20261206). Ran 242 fixture scales × 2 tolerance modes and 4,000 random exact contacts × 6 filters.
- 08:39 UBSan: shift-by-64 UB at the precision limit; debug assertion fails.
- 08:40 Independent error polynomial. My first EE version omitted the ea0 error in the `+ea0` step (gave 32u). I fixed it, and it now matches the archive's 42u. Extensions: depth > 53 gives VF 65u and EE 58u; FMA variants give 37u/35u.
- 08:41 Adversarial exact error search (seed 7, 240k): worst 26.0u·M. Hill-climb (seed 11): 10.2u.
- 08:42 Filter-evaluation accuracy of Eigen pow: ≤ 2.61u. FMA counts under GCC/Clang flag variants.
- 08:43 Cloned Sample-Queries @4d6cce3; 103,085 VF queries; 0 misses under all filters.
- 08:45 Installed libgmp-dev. The rational build fails to link (missing template instantiation); worked around in the harness only. Confirmed rational TI ignores err (identical outputs) and ms (`ms_check`). 0 late TOIs on 400 single-root queries.
- 08:47 `scripts/run_all.sh` clean rerun into `work/repro2`: all outputs identical.
- 08:50 Wrote the reports.

Seeds: gen_queries 20261206; error_search 7; hillclimb 11; archive errsim 1; midpoint 3. Max iterations 10⁶ throughout. Tolerances are as stated per experiment.
- 08:55 User approved the network change. Added 3 hosts to the Default environment. Read Wang et al. arXiv v2: Eq. 5 is VERIFIED as max(x_max,1)^3, scene-level x_max, constants derived using Attene 2020 [1] (not FPG). Located the NYU TOI dataset (handle 2451/74508, WXF roots). Not downloaded yet.
