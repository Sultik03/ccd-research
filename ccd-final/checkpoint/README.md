# Adaptive subdivision in conservative CCD

Open **reports/01_reproduction_report.md** or the PDF for the Phase 0–1 scientific review. The default filter missed eight proven contacts across nine scales. A deeper split policy has measurable offline headroom. Correctness and strong non-ML comparisons precede training.

- `reports/` contains the main findings and repository audit.
- `raw/numerical/` contains fresh upstream-run numerical outputs and the comparison to the original. `raw/local-dependency/` is an independent packaging control.
- `raw/legacy/` contains the regenerated census, query identifiers, work counts, input geometry, native batch and replay timings, and earliest-root bounds.
- `processed/` contains measured aggregates, comparison hashes, classifier-independent work and timing estimates, and reference-quality checks.
- `methodology/` and `reference/` preserve the supplied numerical bundle and earlier reference material. All current scripts are under `scripts/`. Historical experiment sources are under `legacy/`.
- `REPRODUCIBILITY.md`, `EXPERIMENT_PROTOCOL.md`, `RESEARCH_LOG.md` and `provenance/` document commands, dates, dependencies, seeds, limits and decisions.

The source archives can be fetched from their pinned records, verified and processed with `scripts/reproduce.sh`. The delivered processed results and raw census can also be inspected offline.
