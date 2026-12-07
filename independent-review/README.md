# claude_review — independent verification (checkpoint A/B, 2026-12-06)

Start with **DECISION_REPORT.md**. Then:
- REPRODUCTION_REPORT.md: materials inventory, archive reproduction, inherited-number status
- MATHEMATICAL_AUDIT.md: filter, fixture closed form, error bound, precision limit, compiler checks, PDF corrections
- CODE_REVIEW.md: findings by severity, with file:line
- ENVIRONMENT.md and RESEARCH_LOG.md

Reproduce everything: `bash scripts/run_all.sh /path/to/workdir` (needs git, cmake, g++, python3, libgmp-dev, github access).
`tests/` holds C++ harnesses; `scripts/` holds the query generator (exact ground truth), summarizers and error analyses; `results/` holds raw and processed outputs.
`inputs/` (the uploads) and `bin/` are not tracked.
