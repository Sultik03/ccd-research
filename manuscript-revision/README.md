# Runtime Costs of Learned Axis Selection in Conservative Vertex–Face Collision Detection

**Anonymous IEEE conference review manuscript, 8 December 2026.** The PDF is five US Letter pages, including two figures, two tables, the AI-use acknowledgment and 16 references. The author supplied for the self-citation check is Sultan Aubakirov.

## What changed

- The introduction separates three quantities that have different denominators: box tests per query batch, elapsed solver time, and nanoseconds per learner split. The four contributions are matched replay, the decision budget, the workload-specific reversal, and the effect on reported contact times.
- The related work connects conservative CCD to interval subdivision, learned mixed-integer branching, neural-network verification and RLT spatial branching. The RLT paper studies the limited predictive value of a local improvement in an optimization bound. The CCD result asks whether a traversal saves enough actual time to pay for its decisions and whether its accepted box changes the returned TOI.
- The methods distinguish the real-arithmetic corner bound from its guarded binary64 implementation. The break-even identity specifies a common trajectory and positive split count in the same batch and round. Wall-time and work-recovery ratios use their respective denominators.
- Captions define parity, time units, full and hard subsets, and how to read medians and IQRs. The quality discussion includes both directions of TOI change. The conclusion retains the pooled slowdown and explicitly limits the golf-ball result to the measured narrow phase.
- The review removes priority claims and any inference from retrospective scene separation to a prospectively untouched test. Human approval of the AI-use disclosure remains outstanding.

## Frozen scientific findings carried into review

| Estimand | Frozen result | Reading boundary |
|---|---|---|
| Full box tests | Default 4,408,152; learner 3,546,233; teacher 3,486,854. The learner saves 19.55% and recovers 93.55% of this teacher’s savings. | Work recovery compares these three traversals. |
| Live learner / matched default, full and hard | Xeon 1.067 / 1.027; EPYC 1.087 / 1.043. Both hosts miss the joint gate. | Fourteen and eight retained paired rounds. The Xeon hard IQR crosses one. |
| Agreement | 91.96% on sampled teacher-path validation states; 89.46% on learner-path validation decisions; 91.92% on learner-path test decisions. | The validation and test samples have different selection rules. The test scenes had been examined in earlier phases. |
| Matched EPYC learner replay | Full budget 53.85 ns, live increment 81.01 ns per split. Hard 61.20 and 76.79 ns. | Seven retained rounds; includes tape read, feature, dispatch and memory effects. |
| Golf-ball, full and hard | Xeon 0.713 / 0.565; EPYC 0.683 / 0.556. Full saving 0.431 ms per Xeon batch. | 168 of 2,048 default queries split; about 0.19% of pooled full baseline time. |
| Output quality | 0 misses / 3,469 labeled contacts; 0 late or indeterminate / 3,453 exact enclosures; 0 hits / 2,004 certified negatives. Of exact contacts 167 moved earlier and 379 later by more than 10⁻⁶ of a step. | 596 candidate hits on 2,675 label negatives vs 643 under default. Hard-set p95 lead worsened from 0.079049 to 0.083969. Conditional numerical assumptions apply. |

The source of record is commit **84391a7f43b3aef26147b4438c356c216afabeb0** on **publication/frozen-ccd-evidence** in the private repository. Its publication/paper/claims.md maps quantities to raw records and qualifications. The revision changes only the sibling manuscript-revision directory. The two figure PDFs and two table fragments are byte-for-byte copies of the frozen assets. Evaluation, training, geometry processing and performance timing are outside the manuscript build.

## Rebuild and inspect

The editable master is **manuscript.tex**; **references.bib** is the verified database. The included **manuscript.bbl** is the formatted bibliography. The author copy can be typeset by defining the LaTeX macro NamedAuthor before input, or by enabling the named branch in the author block. Add affiliation and contact details only after author confirmation.

On Linux with pdfLaTeX, BibTeX, kpsewhich, coreutils, curl and Poppler, run from this directory:

```sh
bash build.sh ./build
sha256sum -c SHA256SUMS
```

On Debian the TeX packages are provided by texlive-latex-base, texlive-latex-recommended, texlive-fonts-recommended and texlive-publishers. The script prefers the installed IEEEtran class/style if their hashes match. If absent, it downloads just the two matching files from CTAN to the build directory and checks their SHA-256. For offline use, prepopulate build/styles with the matching files. The paper uses IEEEtran class 1.8b and bibliography style 1.14, pdfTeX 1.40.26 and BibTeX 0.99d for this build. The build uses restricted shell escape (TeX Live default); no external figure conversion is needed.

The script writes the PDF, formatted bibliography, three pass logs and BibTeX log to the chosen build directory. The checksums authenticate the distributed files. Byte identity across different TeX installations is not assumed. The verification report documents the final checks and remaining submission requirements.

## Files for the author

- **citation-verification.md** and **index-records.json** give authoritative bibliography evidence, article-level identifiers and SIST limits.
- **ai-use-disclosure.md** contains the acknowledgment and the pending human sign-off.
- **readiness.md** contains the editorial checks and the remaining submission blockers.
- **assets/** contains the two frozen figure PDFs and the two table fragments used by the manuscript.
