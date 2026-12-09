# Independent-review readiness

**Ready for scientific review.** The five-page IEEE conference manuscript presents a negative pooled runtime result, a measured speedup on one workload, and a change in the contact times returned by the same guarded solver. Manuscript editing took place on the local branch manuscript/literature-integration, based on publication/frozen-ccd-evidence at 84391a7f43b3aef26147b4438c356c216afabeb0.

## Checks completed

| Item | Verified outcome |
|---|---|
| Publication build | pdfLaTeX + BibTeX + two further pdfLaTeX passes. Five 612 × 792 pt pages in two columns. All used fonts are embedded. The final pass and BibTeX log contain zero citations or references left undefined, zero font or layout warnings, and zero overfull or underfull boxes. |
| Cross-references | All 16 bibliography entries are cited and present in the compiled PDF. Two numbered figures and two numbered tables are referenced. Eight equation numbers appear once each. |
| Visual inspection | Title, abstract and keywords on page 1, solver equations on page 2, timing table on page 3, both plots and the TOI table on page 4, and the conclusion, acknowledgment and bibliography on page 5. Labels, units, reference directions and captions were checked. |
| Equations | The real-arithmetic corner-range argument precedes the conditional numerical band. Axis eligibility and the teacher’s one-step score are distinguished from acceptance. The paired timing ratio normalizes each scene by loop count. The matched cost identity uses the same learner tape and split count on both sides. Fractions of a time step and spatial length have distinct units. |
| Evidence integrity | Both PDF figures and both LaTeX table fragments match the frozen Git blobs byte for byte. The main work-recovery arithmetic and all the TOI-change denominators were cross-checked against the frozen CSVs. Timing claims retain their original hosts, workloads, paired rounds and controls. No solver or training run was part of this revision. |
| Bibliography | All 16 works have publication, proceedings, institutional or originating-project records. Five works have article-level Scopus EIDs traceable to Scopus deposits in ORCID. Two of those also have WoS accessions deposited by WoS. Eleven works have separate, year-matched source coverage. With Sultan Aubakirov as the sole supplied author, 0/16 have overlapping authorship. |
| Anonymity | The review PDF omits the author name from the text and metadata. The editable source and author-side reports identify Sultan Aubakirov. Share the PDF alone if anonymous review is required. |

The evidential limits remain visible. The three evaluation scenes were previously inspected. All-zero miss and late-return counts apply to their stated reference populations under the guarded VF configuration. The EPYC matched increment is an end-to-end live-minus-replay difference. The two machines and the known golf-ball gain do not establish deployment-wide acceleration.

## Remaining submission blockers

1. **Active conference edition.** The organizer confirms the 2026 SIST meeting took place in May. An applicable future call, deadline, paper track, anonymity rule and bibliography rules still require confirmation. Against the supplied 30% indexing target and 20% self-citation limit, the documented Scopus share is 31.25% and the self-citation share is 0%. The citation report provides public deposits and distinguishes them from direct subscriber exports. Use those exports if an active call requires them.
2. **Human authorship and disclosure approval.** Confirm the final byline, affiliation and contact details, review the scientific text, and approve the system-by-system AI disclosure. The anonymous review PDF and its source do not assert a completed author attestation.
3. **Submission-specific validation.** Apply the active venue’s template and, if requested, its PDF eXpress or equivalent check. The local build and embedded-font check provide editorial validation. No material has been sent to a conference or uploaded to a remote repository as part of this revision.
