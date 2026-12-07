# Runtime Costs of Learned Axis Selection in Conservative Vertex–Face Collision Detection

The release contains a four-page IEEE working manuscript, three table sources, two vector figures and the evidence for the reported claims. The default reproduction path reads frozen records. It never trains, selects a replacement model or measures new runtimes.

| Material | Start here |
|---|---|
| Manuscript, equations, assumptions, figures and tables | [Paper](paper/manuscript.pdf), [LaTeX](paper/manuscript.tex), [CSV, LaTeX and PDF assets](paper/assets) |
| Publication decisions and limitations | [Readiness report](READINESS.md), [claim-to-source index](paper/claims.md), [accepted audit](provenance/accepted-audit.md) |
| Selected model, four finalists and configuration | [Immutable selection](config/selection.json), [protocol and timing inventory](config/protocol.json), [model parameters](models) |
| Verification, archive clocks and independent clocks | [Archive evidence](evidence/archive), [audit evidence](evidence/audit), [checksums](SHA256SUMS) |
| Split IDs, prior sources and data terms | [Frozen split](../ccd-ml/data/splits.csv.gz), [data access](../DATA_ACCESS.md), [pinned source revisions](../kit/provenance/sources.json) |

## Quick review without upstream data

Run in the root of the full release or private checkout. The base is the exported research snapshot at commit `65afc940373a19ddc0667c5d3a20b0806ac40072`. Its required code and manifest are included. The same instructions apply outside a Git working tree. Use ordinary CPython 3.12 on Linux. Omit the `-O` interpreter option. Set `SCRATCH` to an external writable directory. A new run writes only to scratch.

```bash
export PYTHONDONTWRITEBYTECODE=1
SCRATCH=$(mktemp -d)
python3 publication/scripts/verify.py
python3 -m venv "$SCRATCH/venv"
. "$SCRATCH/venv/bin/activate"
python -m pip install --require-hashes -r publication/config/requirements.lock
python publication/scripts/reproduce.py "$SCRATCH/review"
```

The first check uses the standard library. The second regenerates the three CSV and LaTeX tables and both PDF figures, verifies the matched-replay summaries, and checks the paper table bytes. The Python lock records the tested numerical and typesetting-library versions and published distribution hashes. The WXF reader has a separate SHA-pinned source because the official PyPI 1.4.0 release has no wheel. Training dependencies are outside the evaluation path. The historical environment specified scikit-learn 1.9. Its exact patch version and wheel digest were never captured.

## Reconstruct inputs and verify native outputs

The following stages require a C++17 compiler, AVX2 x86-64 CPU, GNU-compatible tools, Git, CMake, curl, tar and disk space for the largest compressed upstream archive plus the build. Use the preceding Python environment. Source archives are checked for size and SHA-256 before consumption. All six geometry/label/root streams and the pinned older data are read from their authors. The result directory is created only after all reference and geometry checks pass. Dataset permissions remain those of the source archives.

```bash
bash publication/scripts/decoder.sh "$SCRATCH/decoder"
export PYTHONPATH="$SCRATCH/decoder"
bash publication/scripts/build.sh "$SCRATCH/native"
python publication/scripts/inputs.py "$SCRATCH/data"
python publication/scripts/reproduce.py "$SCRATCH/native-review" \
    --build "$SCRATCH/native" --data "$SCRATCH/data" --trace-ids
```

For an offline site use `EIGEN_ARCHIVE=/path/to/eigen.tar.gz` and `SPDLOG_SOURCE=/path/to/spdlog-git` for the build. Supply `--archives /path/to/archives --sample-git /path/to/Sample-Queries` to the input command. Local source archives face the same integrity checks as downloaded archives. Network transfer to NYU was unnecessary during preparation because all six canonical archives were retained. The checker reconstructed packed data and reference intervals directly from them, without using the original matrix, cohort or compiled objects.

The first build stage uses the vendored pinned Tight Inclusion source, explicit binary64 configuration, the versioned Phase 2 patch/generators and newly built dependency objects. The second builds the released final driver and the two historical executables needed for comparison. GCC 14.2.0 on the audit EPYC was used for the publication check. Compiler flags include `-O3 -DNDEBUG -march=native -mavx2 -mno-avx512f -fno-fast-math -ffp-contract=off`. Full flags are in the scripts. Historical Xeon logs identify GCC 13.3.0. The original validation bound uses exact rational time-zero point/triangle membership for 23 named queries; the decoder checks this directly from the source coordinates. The final cohort has 10,240/2,849/6,144 train/validation/test rows and 6,126/524/3,453 exact time references.

Normal and observe binaries share an explicit model layout, feature variant, gate and model digest. The frozen evaluator uses one selection record for test details and batch execution. An optional reviewer batch call is `python publication/scripts/frozen.py BINARY INPUTS IDS batch --loops 3`. The publication figures always use the saved paired clocks. A newly measured time is machine-specific and cannot overwrite a released clock.

The native verifier fails on differences in archived fields, incomplete query/reference counts, changes in the teacher tape verification, or failed safety/ranking checks. It compares all saved final validation and test details and six historical fields for B0, B5, B6, and the early tree. It also compares the selected policy after changing its filename. The four finalists' retrospective safety rows are in `evidence/audit/finalist-safety.csv`. The ranking uses only validation-eligible finalists and the unchanged E11 raw timings. With --trace-ids, the reviewer also re-evaluates teacher agreement on sampled validation teacher paths and on native learner paths, and checks the saved counts exactly. The exhaustive sampling manifest is query-by-collection: the SHA-256 covers the retained ordered split-event ordinals as little-endian signed 64-bit integers. A query with no eligible state has an empty digest. No labels are inferred from this manifest.

## Writing and provenance

Compile the working manuscript with a TeX Live installation and `bash publication/scripts/typeset.sh "$SCRATCH/typeset"`. The script uses IEEEtran, fetching the SHA-checked class if absent. Supply authors, affiliations and venue-specific metadata before submission. The three CSV/LaTeX table pairs preserve the denominators and exact source-to-column mapping. Both vector figures use embedded fonts. Numbers and gate failures in the draft are fixed.

`history/submission` and `history/audit` preserve the experimental procedures as source text for provenance. Those files contain the historical paths and include training jobs. Only `publication/scripts` contains operational release entry points. The submitted logs are historical records; publication conclusions use the manuscript and claim index. Raw E4 round-zero, DAgger and final-selection timing blocks are all included with measured round counts. The release verifies their saved blocks without rerunning adaptive experiments. The archive clock values, trained parameter bytes, original data split and audit timing traces are unchanged.

For inspection of executable fitting code, `python publication/scripts/export_training_sources.py "$SCRATCH/fit-source" --native "$SCRATCH/native" --data "$SCRATCH/data"` materializes the original trace collection, tree fitting, model export and DAgger scripts with relocatable paths in a separate directory. This command only writes source; it does not run a fit. The training source can be inspected independently of both the shipped model and reviewer replay. Exact training build provenance remains unknown.
