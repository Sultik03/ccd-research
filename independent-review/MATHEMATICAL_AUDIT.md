# Mathematical audit — Phase B (Claude review, 2026-12-06)

Scope: vertex–face (VF), minimum separation ms = 0, binary64, u = 2⁻⁵³, Tight Inclusion `6f84001a`. Every statement has a status label.

## 1. Filter definitions in the code
| Claim | Evidence | Status |
|---|---|---|
| The code filter is `c · min(M_k,1)³` | `interval_root_finder.cpp:723-726`: `delta = max.cwiseMin(1); return filter * delta.array().pow(3);` | **VERIFIED** |
| M_k = max |coordinate| on axis k over the 8 query points (automatic path) | `ccd.cpp:187-191` passes the 8 query vertices; `interval_root_finder.cpp:719-722` | **VERIFIED** |
| The automatic path triggers on `err_in[0] < 0` only (the y and z entries are not checked) | `ccd.cpp:187` | **VERIFIED** (LOW) |
| Constants: VF 6.661338147750939e-15 = **60u** exactly; EE 6.217248937900877e-15 = **56u**; with ms > 0: VF 68u, EE 64u | Exact rational check, `results/filter_constants.txt` | **VERIFIED** |
| Simulators are told to call the **same** `get_numerical_error` on the scene AABB corners | Upstream README.md:90-105 | **VERIFIED**. So the min(M,1)³ issue also affects the scene-level usage, not only `err = -1` |
| Paper Eq. 5 is `c·max(M,1)³`: ε_x = c·γ_x³ with γ_x = max(x_max, 1), x_max = max over the 8 query vertices of |v_i^x|; c_ee = 6.217248937900877e-15, c_vf = 6.661338147750939e-15 | arXiv:2009.13349v2, Eq. (5) (`results/primary_sources/wang2021_eq5_excerpt.txt`) | **VERIFIED** (primary source, read 2026-12-06 after network access was added) |
| The paper computes the tolerances (5) and (8) "for the whole scene": x_max over all vertices of the simulation | arXiv v2, results section (same excerpt file) | **VERIFIED**. The code's automatic path uses per-query M, the paper scene-level M. The README tells users to pass the scene AABB |
| How the constants were derived | The paper says only "derived using [1]", where [1] = M. Attene, *Indirect predicates for geometric constructions*, Computer-Aided Design 126 (2020). There is no derivation and no statement of assumptions in the text | **VERIFIED**. This corrects the PDFs, which attribute the constants to an "FPG-style generator" |
| Paper describes BFS with a time-sorted queue | arXiv v2, Algorithm 1 text | **VERIFIED**. The code default at 6f84001a is bucket-DFS, so inherited results must state which solver they used |
| The filter's own evaluation error (Eigen vectorised `pow`, 59 FMAs) | ≤ 2.61u relative over 1.9 M samples with M ∈ [2⁻³²⁰, 1] (`results/filter_eval_accuracy.txt`). The automatic filter is subnormal for M ≲ 2⁻³²⁵ and **exactly 0 for M ≤ 2⁻³⁶⁰** | **VERIFIED** (negligible next to the 49u vs 60u slack) |

## 2. The scaled fixture
Fixture as specified: s = 2⁻¹⁰·2ᵏ, d = 2⁻⁶⁵·2ᵏ, triangle stationary, point crosses the plane only at t = 1/2. Exact ground truth: F is affine in (t,u,v), and the unique zero is t* = 1/2, (u,v) = (1,0). The point touches vertex B. This is a degenerate grazing contact. **VERIFIED analytically.**

Closed form (x-axis, root box). fl(B_x − A_x) = fl(−d − s) = −s, because d = ulp(s)/8. The computed corner maximum is therefore −d, while the exact maximum is 0. The root box is pruned iff d > ε. With the automatic filter:
- k ≤ 10 (M = s ≤ 1): d > 60u·s³ ⇔ 2^(18−2k) > 60 ⇔ **k ≤ 6**
- k ≥ 10: d > 60u ⇔ 2^(k−12) > 60 ⇔ **k ≥ 18**

So the prediction is: miss iff k ≤ 6 or k ≥ 18. In coordinate terms that is M ≤ 1/16 or M ≥ 256. This is **VERIFIED** against the real library over 242 scales, k ∈ [−1000, 1000] (`results/fixture_scaledtol_rows.csv`). The automatic filter hits exactly for k ∈ {7,…,17}.

Results from my independent harness (`tests/filter_harness.cpp`; tolerance 10⁻⁶·2ᵏ, as in the archive):

| Filter | Misses / 242 | Late | TOI = 0 | Typical TOI |
|---|---|---|---|---|
| automatic 60u·min(M,1)³ | **231** | 0 | 0 | 0.49951171875 when hit |
| paper 60u·max(M,1)³ (per-query M or scene M) | 0 | 0 | **194** (k ≤ −40 and k ≥ 40) | 0.4995… otherwise |
| linear 50u·M + 2⁻¹⁰⁰⁰ | 0 | 0 | 2 (k = −1000, −990, where η > geometry) | 0.49951171875 |
| linear 64u·M + 2⁻¹⁰⁰⁰ | 0 | 0 | 2 (same) | 0.49951171875 |
| ε = 0 (negative control) | 242 | – | – | – |

With a fixed tolerance of 10⁻⁶, both linear filters reach the dyadic precision limit for k ∈ [50, 1000] (96 scales). They then return "hit" with TOI = 0.5, which is not late (see §5).

## 3. Does the failure generalise? (new experiments)
**3a. Random exact interior contacts.** 4,000 queries in total (`scripts/gen_queries.py`, seed 20261206): 10 configurations × 400. Translation T ∈ {0, 2⁵…2³⁰}, size L ∈ {2⁻⁴⁰, 2⁻²⁰, 1, 2²⁰}. The relative motion is a translation, so F is affine and t* = 1/2 is unique and exact (checked in rational arithmetic).
- **0 misses and 0 late TOIs for every filter, including ε = 0** (`results/filter_summary.txt`).
- The paper filter destroys TOI quality as scale grows: TOI = 0 for 38/400 queries at T = 2¹⁵ and for **400/400 at T ≥ 2²⁰** (coordinates ~10⁶). At L = 2⁻⁴⁰ its median TOI lead is 0.0095 and p95 is 0.082, against 2.4·10⁻⁷ for the linear filters.
- The linear filters match ε = 0 exactly up to T = 2²⁰. At T = 2³⁰ the 64uM lead grows (median 1.0·10⁻⁵ against 4.8·10⁻⁷), because ε then exceeds the 10⁻⁶ tolerance. That is the honest cost of a large M.
- Limitation: this family has affine F (translating triangle). It does not exercise the tu and tv terms.

**3b. CCD Sample-Queries (real benchmark sample).** 103,085 VF queries, 417 positive (`results/sample_vf_perscene.txt`). **0 missed positives under every filter, including ε = 0.** Hits on label-negative queries: automatic 85, paper 103, linear 85, zero 39. These are almost all in erleben-cube-cliff-edges and erleben-cube-internal-edges. Without certified separation they cannot be called false positives.

**Interpretation (VERIFIED for these data, HYPOTHESIS beyond them).** The automatic filter is unsound in the worst case at both small and large M, as a closed-form, reproducible fact. But I found no case outside the constructed sub-ulp grazing fixture where any filter choice, or no filter at all, changes a Boolean on positives. RQ5 is therefore a soundness and worst-case result, not (yet) a practical-impact result. The paper should not imply that realistic simulations lose contacts unless the NYU census shows it.

## 4. Forward-error derivation (VF corner evaluation)
Operation order taken from `avx.cpp:105-111` and `:128-139`:
`x(τ) = fl(fl(fl(x₁−x₀)·n)/2ᵖ + x₀)`, `pt = fl(fl(fl(g₁·n_u)/2^p_u + fl(g₂·n_v)/2^p_v) + f₀)`, `F = fl(v − pt)`. Here n is the uint64 numerator converted to double.

I re-derived the running error bound with my own code (`scripts/error_bound_check.py`, written from the C++ source and not from `vf_error_poly.py`). Magnitude bounds used: |x(τ)| ≤ M, |gⱼ| ≤ 2M, |g₁σ_u + g₂σ_v| ≤ 4M (the VF box is not clipped to u+v ≤ 1, so corners reach u+v = 2), |pt| ≤ 3M (since |1−u−v| ≤ 1), |v − pt| ≤ 4M.

| Case | First-order bound | Full polynomial | Status |
|---|---|---|---|
| VF, exact parameters | **49u·M** | 49u + 190u² + 395u³ + 512u⁴ + 426u⁵ + 220u⁶ + 64u⁷ + 8u⁸, identical to the archive | **CONDITIONAL THEOREM** (independently re-derived; needs a supervisor sign-off) |
| EE, exact parameters | 42u·M | identical to the archive | CONDITIONAL THEOREM (out of main scope) |
| VF, numerator > 2⁵³ (parameter rounded) | **65u·M > 60u** | `results/error_bound_check.txt` | proof gap for 0.92 ≲ M ≲ 1.04 |
| EE, numerator > 2⁵³ | **58u·M > 56u** | same | **new**: EE has the same gap |
| VF, hypothetical FMA contraction (lerp; lerp + pt) | 37u / 35u | same | bound only improves (contraction removes roundings) |
| Naive term-wise γₖ bound (no magnitude reuse) | 111u | – | cannot prove 60u. The magnitude-aware running bound is necessary |

**Assumptions (all required):**
- (A1) RN binary64.
- (A2) Every parameter numerator has ≤ 53 significant bits, i.e. per-axis depth ≤ 53. Given the eligibility mask `width > tol`, the maximum depth on axis i is ⌈log₂(1/tolᵢ)⌉ for **every** admissible policy, so (A2) holds whenever tolᵢ ≥ 2⁻⁵². This can be checked per query from the tolerances, without logging.
- (A3) No reassociation or reciprocal transforms (`-ffast-math` is forbidden; see §6).
- (A4) No overflow: roughly 2M·2^p_max < DBL_MAX.
- (A5) Subnormal results add at most 2⁻¹⁰⁷⁵ each. The paper filter's 60u floor covers this. A linear filter needs η > 0.
- (A6) ms = 0.

**Consequences.**
- Under A1–A6, the paper filter 60u·max(M,1)³ ≥ 60u·M > E for all M, so it is sound: **CONDITIONAL THEOREM**. Scene-level M ≥ query M keeps this sound, only looser.
- The automatic filter 60u·min(M,1)³ is **not** an upper bound for M < 1 (it scales as M³ while the error scales as M), nor for M > 1 (it stays constant at 60u while the error grows as M). **VERIFIED** by the counterexample.
- Linear filter ε = C·u·M + η:
  - C = 50 is sound under A1–A6 with about 1u of slack. The rounding of ε's own evaluation (relative u) is covered: 50uM(1−u) > E.
  - **C = 64 does not cover a violation of (A2)**, because 65u > 64u. Sound choices: C ≥ 66 for VF, or C = 64 plus a guard that tolᵢ ≥ 2⁻⁵². Status: **CONDITIONAL THEOREM, pending independent human check.**
- η = 2⁻¹⁰⁰⁰ is far more than A5 needs (~2⁻¹⁰⁷²). It only matters at absurd scales (k ≤ −990, TOI = 0).

**Empirical error search** (`scripts/error_search.py`, seed 7, 240,000 exact comparisons; `results/error_search_seed7_N20000.txt`):
- Targeted strategies: M ≈ 1, 54–63-bit numerators, parameters near 1 (u+v → 2), near-cancelling coordinates.
- Worst observed: **26.0u·M (VF)** and 11.6u·M (EE). The archive's non-adversarial search reported 5.6u.
- 0 cases above 49u, 0 above the paper filter. The automatic filter is exceeded in 52,009 of 240,000 samples.
- A hill-climb (`results/hillclimb_seed11.txt`) reached only 10.2u.
- None of this is proof. It is consistent with the bound, and shows the bound is not tight (≈2×).

## 5. Precision limit and overflow
| Finding | Evidence | Status |
|---|---|---|
| At per-axis depth 63, `Interval::bisect` creates denominator power 64, and `pow2(64)` is a shift by 64. That is **undefined behaviour** | UBSan: `interval.cpp:16:18: shift exponent 64 is too large`; a debug build aborts on its own assertion at `interval.cpp:116` | **VERIFIED** |
| In the x86 release build, the overflow check (`interval_root_finder.cpp:163`) still fires. Bucket-DFS then returns hit with TOI = lower t of the current box (`:662-668`) | 96/242 fixed-tolerance fixture scales: hit, TOI = 0.5, not late; release and UBSan builds give identical outputs | **VERIFIED** for this compiler/arch only. Correctness relies on UB |
| A learned policy cannot reach the precision limit on an axis that the default could not reach: the depth cap ⌈log₂(1/tolᵢ)⌉ is policy-independent | Code: `find_next_split` masks `widths > tols`; acceptance when all widths ≤ tol | **VERIFIED** by inspection. This corrects critical-review A4 in part: a policy can change *whether* that depth is reached before termination, not the cap |
| NaN corners are ignored unless they are in position 0 (`min_max_array`, `interval_root_finder.cpp:17-30`). An inf−inf corner could therefore be dropped from the hull and a box pruned unsoundly | Inspection only; needs overflow (A4) | HYPOTHESIS (extreme inputs only) |

## 6. Compiler transformations
`function_vf` is written as mul → div → add, which gives no contractible a·b+c pattern. Measured on `avx.cpp` (`results/fma_flags_avx.txt`):
- GCC 13 with `-std=c++17`, `gnu++17`, `-ffp-contract=fast`, `=off`: 0 FMA, 24 divisions.
- Clang 18 with default or `-ffp-contract=fast`: 0 FMA, 24 divisions.
- `-ffast-math` (both compilers): **16 FMA, 12 divisions**. Reciprocals and reassociation are then present, and the derivation does not apply.

Status: **VERIFIED** for these compilers.
Risk: a refactor to `(x1-x0)*t + x0` with a precomputed t would allow contraction. That still stays within the bound (37u), but any change to `avx.cpp` needs the derivation redone. Codex must not enable `-ffast-math` or LTO-specific reordering without re-checking.

## 7. Checks of claims in the methodology PDF (Q1/Q2)
| PDF claim | Finding | Status |
|---|---|---|
| Corner index = 4t + 2u + v; t-edges (0,4),(1,5),(2,6),(3,7); u-edges (0,2),(1,3),(4,6),(5,7); v-edges (0,1),(2,3),(4,5),(6,7) | Matches `avx.cpp:125-145` | **VERIFIED** |
| κᵢ = 3 × the largest L∞ root-box edge difference along i; default rule = smear frozen at the root | `ccd.cpp:76-107`: tolᵢ = δ / (3·max over the 4 root i-edges of ‖Δᵢ F‖∞). So argmax wᵢ/tolᵢ = argmax wᵢ·Sᵢ^root | **VERIFIED** |
| Child corners = exact averages of parent corners | Reproduced (archive script). Follows from multi-affinity | **VERIFIED** |
| Unit test (c): "averaged corners match direct evaluation within 16u·M" | Not justified. Each value can be off by up to 49uM, so the gap can reach ≈ 98.5uM. 8u was observed at M = 1. Use ≈ 100uM, or compare against exact rationals | **CORRECTION** |
| Hansen H ≡ 0 when the face is stationary or purely translating | F is then affine in (t,u,v) | **VERIFIED** |
| "rational/ccd.cpp … adds that float band to the exclusion test"; "pass err = 0 to the rational root finder" | **False.** The band is computed but never used: `rational/interval_root_finder.cpp:237` passes `Array3::Zero()`, and `err_and_ms` (`:217-220`) is dead. Results with err = −1 and err = 0 are identical (`results/filter_runs/rational_fixture.csv`) | **VERIFIED (correction)** |
| "Certify d_min > δ with rational TI using ms = δ" | **Invalid.** Rational TI ignores ms. Test: true distance 2⁻¹⁰, ms = 2⁻⁷. Float TI reports a hit; rational TI reports no hit (`results/ms_check.txt`). This protocol would issue **false separation certificates** | **VERIFIED (correction)** |
| Rational TI is "the same branch-and-bound" with the "same split-rule hook" | It is not. It splits round-robin (`:250`), uses `std::stack` DFS that is not t-ordered (`:212`), stops on width only, and uses a fixed 10⁻⁶ tolerance (`rational/ccd.cpp:68`). It cannot isolate rounding effects in a split-rule comparison without being rewritten | **VERIFIED** |
| Rational TI TOI is a conservative lower bound | Not guaranteed, because its DFS order is not t-ordered. Not observed on 400 single-root queries (0 late) | HYPOTHESIS (needs multi-root queries) |
