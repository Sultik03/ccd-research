# Conservative continuous collision detection research

**Resume from the completed Phases 4–6.** The fitted models and measured timings did not support deploying a learned axis policy for a solver speedup on the held-out workloads. Read the [combined feasibility report](reports/phases-4-6.md) or [PDF](ccd-ml/feasibility.pdf).

| Need | Location |
|---|---|
| Trained parameters and validation selections | [Models](ccd-ml/models/) |
| Raw timings, query outputs, intervention costs, native inference overhead and accuracy tables | [ML results](ccd-ml/results/) |
| Frozen train/validation/test membership, geometry hashes, sample masks and hard deciles | [Split IDs](ccd-ml/data/splits.csv.gz) |
| Native C++ and Python training, selection and benchmark scripts | [C++](ccd-ml/src/) · [Python and build scripts](ccd-ml/scripts/) · [Generated native code](ccd-ml/generated/) |
| Experimental configuration, dependencies and host | [Protocol](ccd-ml/PROTOCOL.md) · [Python versions](ccd-ml/requirements.txt) · [Environment](ccd-ml/provenance.json) |
| Guarded numerical configuration and classical baselines | [Phase 2–3 reports](ccd-p2/reports/) · [Measurements](ccd-p2/results/) |
| Original feasibility benchmarks, numerical review and verification | [Pilot](kit/) · [Phase 1](ccd-final/checkpoint/) · [Independent review](independent-review/) · [Traversal selection](ccd-selection/) |
| Dataset sources, omitted input hashes, upstream attribution and export scope | [Data access](DATA_ACCESS.md) · [Input checksums](upstream-input-checksums.json) |

## Open in Claude Code

With GitHub read access, clone normally and open the extracted working tree with Claude Code.

```bash
gh repo clone Sultik03/ccd-research
cd ccd-research
python3 verify_export.py
claude
```

The verification command uses only Python's standard library and reads the saved files. It checks SHA-256, frozen split membership, model artifacts and the saved timing panels. It does not run a solver or train a model. The repo uses ordinary Git throughout.

Archived phase guides describe the original full-data workspace used to run the experiments. For an independent rerun, obtain the appropriate original inputs and restore the layouts described in [DATA_ACCESS.md](DATA_ACCESS.md). Existing CSVs and model parameters are ready for analysis immediately.
