# Repository map

## Reading order

Start with the numerical solver, then the policy interface, and finally the learning and measurement scripts. The links below point to the existing implementation, not a separate simplified solver.

| Step | File | Purpose |
| --- | --- | --- |
| 1 | [Upstream root finder](third_party/Tight-Inclusion/src/tight_inclusion/interval_root_finder.cpp) | Interval inclusion tests, subdivision and traversal |
| 2 | [Classical policies](ccd-p2/src/policies.hpp) | Width, edge-based ranking and analytical child estimates |
| 3 | [Native model](ccd-ml/src/learning.hpp) | Eligible-axis mask, feature extraction, model loading and inference |
| 4 | [Policy hook](ccd-ml/generated/decision.inc) | Dispatches policies at the solver's split decision |
| 5 | [Experiment harness](ccd-ml/src/experiment.cpp) | Runs native solves, collects labels and records measurements |
| 6 | [Training](ccd-ml/scripts/fit.py) | Fits ridge and shallow tree models; performs one training-only aggregation round |
| 7 | [Evaluation](ccd-ml/scripts/evaluate.py) | Validation selection and held-out comparisons |
| 8 | [Main report](reports/phases-4-6.md) | Runtime results, quality checks and limitations |

Read the [frozen protocol](ccd-ml/PROTOCOL.md) before interpreting the experiments.

## Learning pipeline

The main models regress three action costs rather than directly predict collision existence. A counterfactual label measures the total inclusion-test count after forcing one eligible split and completing the query with the default policy. The relative target is the clipped logarithm of the action cost divided by the best eligible cost. A separate imitation control uses the local teacher decision.

Native inference predicts scores for eligible axes, prefers the default on ties and uses the default when the predicted advantage is insufficient. The early learned policy intervenes during the first eight split events; the secondary all-depth experiment has a separate balance restriction. See the protocol for the full definitions.

## Saved artifacts

| Location | Role |
| --- | --- |
| ccd-ml/data/ | Frozen split IDs and sampling metadata |
| ccd-ml/models/ | Trained model parameters |
| ccd-ml/results/ | Recorded experimental measurements |
| ccd-ml/generated/ | Generated solver source variants |
| ccd-ml/scripts/ | Training, evaluation, source generation and verification |
| ccd-p2/ | Earlier numerical and baseline experiments |
| ccd-final/checkpoint/ | Reproduction records and historical evidence |
| kit/ | Initial experimental toolkit |
| ccd-selection/ | Earlier selection experiments |
| independent-review/ | Numerical audit material |
| noisy-project/, noisy-src/, replay-project/, replay-src/, variant-src/ | Historical build/source variants |
| derived/ | Supporting derived artifacts |
| third_party/ | External source and licenses |

The historical directories remain in place because scripts, reports and checksums reference their paths. Do not edit saved measurements or trained model files as part of a readability refactor. Use a separate working branch for source changes and compare behavior against the preserved reference before merging.

The GitHub export is not a complete native reproduction environment. See [DATA_ACCESS.md](DATA_ACCESS.md) for the missing inputs and restoration requirements.
