# Checkpoint decision report — Phases A–B only (Claude review, 2026-12-06)

No ML training, baselines or timing were run, as instructed. BASELINE_VALIDATION.md and ML_REVIEW.md are deliberately not created yet.

## Status summary
| Item | Status |
|---|---|
| Archive integrity (15 SHA-256) and reproduction (6/6 outputs byte-identical) | **REPRODUCED (exact)** |
| Pinned revision = current upstream HEAD (v1.1.0) | **VERIFIED** |
| Code uses 60u·min(M,1)³ (VF) / 56u·min(M,1)³ (EE) | **VERIFIED** |
| Paper Eq. 5 = c·max(x_max,1)³ with scene-level x_max; constants "derived using" Attene 2020 (indirect predicates), no derivation given | **VERIFIED** (arXiv v2) |
| Automatic filter misses the exact fixture iff M ≤ 1/16 or M ≥ 256 (closed form, 242 scales) | **VERIFIED** |
| Paper filter sound but returns TOI = 0 at large/small scale (fixture and 400/400 generic contacts at M ≈ 10⁶) | **VERIFIED** (sound: CONDITIONAL THEOREM) |
| VF error ≤ (49u + O(u²))·M under A1–A6 | **CONDITIONAL THEOREM** (independently re-derived; needs human sign-off) |
| Linear filter 50u·M + η sound under A1–A6; 64u·M + η needs a depth guard | **CONDITIONAL THEOREM** |
| Practical impact: misses on non-constructed data | **None observed**: 0/417 sample positives and 0/4,000 random contacts missed, even with ε = 0 |
| Rational TI as reference (ms certification, err = 0, same search) | **FAILED as specified** (C1, H1, H2) |
| NYU census and all inherited headroom numbers | **NOT YET REPRODUCED** (data now reachable; download and census pending) |
| Codex comparison | **Not possible** (no Codex artifacts) |

## Recommendations (prioritised)
1. **Data access: done (2026-12-06).** archive.nyu.edu, arxiv.org and continuous-collision-detection.github.io were added to the Default environment. Next: download the 6-scene query, Boolean and root archives (about 2.3 GB) and run the census. Exact TOIs need a WXF parser for the Mathematica roots (e.g. `wolframclient`'s binary deserializer, which needs no Mathematica kernel; to be verified), or an independent exact root isolation. The Dec 3 dossier is still needed for the inherited numbers.
2. **Before freezing the filter, measure the per-query and per-scene M distribution on NYU VF.**
   - If M stays within about [1/16, 10]: the automatic and paper filters behave alike in practice. Pick the paper filter (published and conditionally proven) and say why.
   - Otherwise, use 50u·M + η or 64u·M + η with a tol ≥ 2⁻⁵² guard, labelled as experimental and conditional.
   - Use one filter for every policy in all speed comparisons. Keep the automatic filter only in the audit.
3. **Replace the rational-TI reference plan.** Build a small exact reference: Python Fractions, or a patched copy of the rational finder in the review branch. It must honour ms, use err = 0, stay t-ordered, accept a split-rule hook, and have no iteration cap. For exact t*, use root isolation of the coplanarity cubic plus an inside test (the NYU/Mathematica labels exist for that dataset). Codex should not proceed with the rational-TI steps as written.
4. **Reframe RQ5 honestly.**
   - The defensible claims: a closed-form, scale-exact counterexample to the implemented filter; a conditional proof that the published filter is sound; and a demonstration that it is not scale-invariant (TOI collapse).
   - Not claimed: practical misses. Those need NYU evidence; so far there is none.
   - This still supports a fallback "audit + headroom + smear baseline" paper. Novelty and indexing claims still need checking.
5. **Add to Codex's spec:**
   - Per-query check that minᵢ tolᵢ ≥ 2⁻⁵² (secures A2 and avoids UB).
   - Report overflow and iteration-cap returns as their own category.
   - No `-ffast-math`.
   - State the solver explicitly (`BUCKET_DEPTH_FIRST_SEARCH`, the default).
   - Unit test (c) tolerance of about 100u·M.
   - Treat spdlog stdout lines in parsers.
6. **Before any paper text:** a supervisor or ChatGPT should independently check the 49u derivation (MATHEMATICAL_AUDIT §4).

## Blockers and open questions
- No Codex artifacts, no Dec 3 dossier, no revised 34-page report. The NYU data is located but not yet downloaded.
- Which coordinate units and magnitudes do the target scenes use? This decides whether the filter issue matters in practice.
- Resolved: Eq. 5's M is scene-level in the paper (the code's automatic path is per-query).
