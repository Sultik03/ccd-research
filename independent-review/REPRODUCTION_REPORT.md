# Reproduction report — Phase A (Claude review, 2026-12-06)

## 1. Materials inventory
| Expected material | Status |
|---|---|
| CCD_Research_Master_Brief (.docx, v1.0) | Present. Read in full. |
| Critical review PDF (11 pp.) | Present. Read in full. |
| CCD methodology: three mathematical questions PDF (12 pp.) | Present. Read in full. |
| ccd-methodology.zip | Present. Verified against SHA256SUMS: 15/15 OK. Zip CRC test clean. |
| Dec 3 experimental dossier, previous repositories, raw NYU logs | **MISSING** |
| Codex implementation, logs, reports | **MISSING**. The workspace held only the four uploads: no git repo and no Codex branch. |
| Revised 34-page Claude report (source of the "REPORTED" numbers) | **MISSING** |
| NYU / Belgrod TOI dataset (1,052,610 queries) | **Located, not yet downloaded.** NYU handle 2451/74508 ("Full scene and time of impact dataset", issued 2024-03-31). It holds the 6 scenes armadillo-rollers, cloth-ball, cloth-funnel, n-body-simulation, puffer-ball, rod-twist, with rational CSV queries, Mathematica Booleans and **roots in Mathematica WXF**. The archives total about 9 GB, about 2.3 GB without the PLY frame tarballs for puffer-ball and rod-twist. File list and README: `results/primary_sources/` |
| Wang et al. 2021 (Eq. 5) | **Read** (arXiv:2009.13349v2) after network access was added on 2026-12-06 |

Upload SHA-256 (as received): zip `bfcbb003…a62a6b`, brief `1f31aed1…84963`, review `146c8aa0…f689`, methodology `22c4703e…3712`.

## 2. Archive reproduction (`build_and_run.sh`, unmodified, fresh workdir)
Command: `bash bundle_ro/build_and_run.sh /home/user/work/repro1` (31 s). Log: `results/archive_repro/build_and_run.log`.

| Output | Result | Status |
|---|---|---|
| cex.txt (real library, 9 scales × 3 filters) | byte-identical | **REPRODUCED (exact)** |
| fixture_scale.txt | byte-identical | **REPRODUCED (exact)** |
| errsim_seed1_N20000.txt (5.566u VF, 3.581u EE) | byte-identical | **REPRODUCED (exact)** |
| midpoint_check.txt (max 8.88e-16) | byte-identical | **REPRODUCED (exact)** |
| vf_error_poly.txt (49u VF / 42u EE) | byte-identical | **REPRODUCED (exact)** |
| fma_check (avx.cpp.o: 0 FMA) | identical to `fma_check_clean_build.txt` | **REPRODUCED (exact)** |

What this establishes: the scripts and the pinned build are deterministic across two hosts (2.10 vs 2.30 GHz Xeon, same compiler).
What it does not establish: that the scripts are correct. Same code and same inputs give the same output. Correctness is checked by the independent harnesses in MATHEMATICAL_AUDIT.md.

Note on `outputs/fma_check.txt`: its 60 FMAs in `interval_root_finder.cpp.o` all come from Eigen's vectorised `pow` inside
`get_numerical_error` (59), plus one in an fmt `long double` formatter. None are in the corner evaluation (`results/fma_counts.txt`).

## 3. Pinned revision vs upstream
`git ls-remote` on 2026-12-06 gives `HEAD = refs/heads/main = refs/tags/v1.1.0 = 6f84001a…`. **The pinned revision is current upstream (VERIFIED).**
Minor point: `config.hpp` still says version "1.0.4" although the tag is v1.1.0 (LOW).

## 4. Inherited findings (brief §13)
| Inherited number | Status | Reason |
|---|---|---|
| 1,052,610 / 1,027,687 / 24,923 NYU queries | **NOT REPRODUCED (blocked)** | Dataset host blocked; no manifest supplied |
| ~24% fewer tests, ~2.6× slowdown (lookahead) | **NOT REPRODUCED (blocked)** | No dossier, code or data |
| 25.3% / 17.8% replay savings, 58 ns budget | **NOT REPRODUCED (blocked)** | Same |
| 3,694 changed TOIs | **NOT REPRODUCED (blocked)** | Same |
| "Eight missed contacts across nine scaled instances" (automatic filter) | **REPRODUCED and extended** | 8/9 archive scales miss. Over 242 scales k ∈ [-1000, 1000] the automatic filter hits only for k ∈ [7, 17], which matches the closed form in MATHEMATICAL_AUDIT.md §2 |

All of these remain **REPORTED** and must not be described as reproduced in any paper text.

## 5. Substitute data used (honest scope)
`Continuous-Collision-Detection/Sample-Queries@4d6cce3` is the Wang et al. 2021 benchmark sample, not the 6-scene Belgrod TOI dataset. I used its VF part: 103,085 queries (417 positive), 15 scenes, with Boolean ground truth only and no exact TOI. Every coordinate is an exact binary64 value (0 inexact). Census: `results/sample_vf_census.txt`.

## 6. Reproducibility of this review
`scripts/run_all.sh WORKDIR` rebuilds everything from git and reruns every experiment below (2 min 17 s).
A clean rerun into `/home/user/work/repro2` gave identical results: 13/13 filter CSVs, both rational runs (timings excluded), error-bound and error-search outputs, filter-accuracy, ms check, census and UBSan findings.
