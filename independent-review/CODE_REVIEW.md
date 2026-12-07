# Code review — Tight Inclusion 6f84001a and the methodology bundle (Claude review, 2026-12-06)

**No Codex implementation was available.** Phase F review of Codex's work has not started. The findings below cover (a) upstream Tight Inclusion, insofar as it affects this research, and (b) the methodology archive and PDFs. Paths are relative to the TI repo (`src/tight_inclusion/…`) or to the archive.

## CRITICAL (invalidates a planned conclusion or protocol if not fixed)
**C1. The rational TI cannot serve as the planned reference: it ignores `err` and `ms`.**
- Evidence: `rational/interval_root_finder.cpp:237` passes `/*box=*/Array3::Zero()`; `err_and_ms` (`:217-220`) is computed and never used. `rational/ccd.cpp:68-80` ignores its `err` argument.
- Test: `tests/ms_check.cpp` uses true distance 2⁻¹⁰ and ms = 2⁻⁷. Float TI reports a hit; rational TI reports no hit.
- Consequence: the methodology PDF's Q2 plan ("certify d_min > δ with rational TI using ms = δ") would issue false separation certificates. Its false-positive metric would then be wrong.
- Fix: write a dedicated exact reference that honours ms, is t-ordered, has a configurable split rule, and uses exact (u,v) domain handling. Or patch a copy of the rational finder in the review branch, with tests. Never use the unpatched API for certification.

## HIGH
**H1. The rational TI is a different search, not "the same branch-and-bound".**
- Differences: round-robin split (`rational/interval_root_finder.cpp:248-253`); `std::stack` DFS that is not t-ordered (`:212`); width-only stopping (no box-in, no co-domain tolerance); fixed 10⁻⁶ tolerance (`rational/ccd.cpp:68`). Its VF path also calls `get_numerical_error(vlist, false, …)` with the **EE** constant (`rational/ccd.cpp:76`), although that value is unused.
- Consequence: float-vs-rational differences mix rounding effects with search-order effects, so they cannot attribute anything to the split rule.
- Fix: as C1.

**H2. The rational build does not link at the pinned commits.** `rational::Rational::operator><Rational>` is declared but never instantiated in rational-cpp `1e91438`. The workaround is `tests/rational_link_fix.cpp`, linked into my harnesses only. Anyone reproducing "rational TI" results must document an equivalent fix.

**H3. The paper filter is not scale-invariant, so choosing it as "the main filter for all speed comparisons" is unsafe until NYU coordinate magnitudes are known.** At M ≈ 10⁶, 400/400 random exact contacts return TOI = 0. At M ≈ 10⁻¹² the median lead is 0.0095. If NYU scenes have M ≫ 10 or M ≪ 1, the paper filter changes TOIs and work for every policy, confounding the ML comparison. Fix: measure the per-query M distribution on NYU before freezing the filter. Use the same filter for all policies. See DECISION_REPORT.md.

**H4. The precision-limit path relies on undefined behaviour.** `interval.cpp:16` (`a << b` with b = 64) is reached from `Interval::bisect` at depth 63. The debug assertion `interval.cpp:116` fails. In the release x86 build the check at `interval_root_finder.cpp:163` happens to catch it. Reached only when tolᵢ < 2⁻⁶², which is policy-independent (MATHEMATICAL_AUDIT §5). Fix for experiments: assert or log `min(tol) ≥ 2⁻⁵²` per query (this also secures assumption A2), and report overflow returns as their own category.

## MEDIUM
- **M1.** `min_max_array` (`interval_root_finder.cpp:17-30`) ignores NaN unless it is at index 0. An overflowed corner could be dropped from the hull. Needs |coords|·2^p near DBL_MAX: state it as an assumption (A4).
- **M2.** Legacy `DEPTH_FIRST_SEARCH` uses `cmp_time` with `>=` (`interval_root_finder.cpp:232-234`). That is not a strict weak ordering, so it is UB in `std::priority_queue`. The **default** solver is `BUCKET_DEPTH_FIRST_SEARCH` (`ccd.hpp:59/102/148`), whose `std::map<NumCCD,…>` key uses a valid strict ordering for canonical NumCCDs. BFS `horiz_cmp` is also strict, because `>=` is only applied when the levels differ. So the brief's "comparator issue" **does not affect the default solver**. Verify which solver any inherited result used.
- **M3.** The README (line 81) says BFS is the default and recommended. The code default is bucket-DFS. Every report must state the solver explicitly.
- **M4.** Methodology unit test (c) uses a 16u·M tolerance, which is not justified (MATHEMATICAL_AUDIT §7). Use about 100u·M, or exact rationals.
- **M5.** Proposed linear filter C = 64 does not cover numerators above 2⁵³ (needs C ≥ 66 for VF). Pair it with the tol ≥ 2⁻⁵² guard, or raise C.
- **M6.** The archive's `errsim.py` draws parameters with ≤ 40-bit numerators (`rnd_param(maxpow=40)`), so it never tests assumption A2. Its 5.6u worst case comes from a non-adversarial distribution. My targeted search reaches 26u.

## LOW
- `ccd.cpp:187` checks only `err_in[0] < 0`.
- `config.hpp` reports version 1.0.4 at tag v1.1.0.
- `rational/interval_root_finder.cpp:109-123`: the NumCCD overload of `function_f_vf_rational` calls `function_f_ee_rational`. It is unused (dead code), but wrong.
- spdlog writes "overflow occured" to **stdout**, which corrupts CSV output from naive harnesses. My summarizer attributes these lines explicitly.
- The archive README says "use 64u until proven". See M5.

## Correct as written (checked, no issue)
- Corner indexing.
- Midpoint identity.
- Smear/Hansen formulas without double-counting width (as definitions; no implementation exists yet to check).
- Default rule = smear frozen at the root.
- VF box corners reach u+v = 2 (children are dropped only when lower(u)+lower(v) > 1, `interval_root_finder.cpp:186-209`).
- Bucket-DFS returns the minimum pending t.lower, so the TOI is conservative given sound pruning.
- The filter constants are exact multiples of u.
- The archive's operation-order simulation matches `avx.cpp` (`(x1-x0)*n/2^p + x0`, left to right).
