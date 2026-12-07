# Headroom before fitting a model

| Oracle | Quality screen | Same-round saving¹ | Split-round saving¹ | Split-round vs best fixed |
|---|---|---|---|---|
| Fixed-policy portfolio | No | 10.3% | 10.1% | 10.1% |
| Fixed-policy portfolio | Yes | 8.4% | 8.2% | 8.2% |
| First split only | No | 4.1% | 2.8% | -0.4% |
| First split only | Yes | 4.1% | 2.8% | -0.4% |

¹ Relative to pristine default. The 576 test-panel queries were sampled uniformly within each scene, 192 per scene. A native per-query timer used 1–64 calls per clock interval. Median times from rounds 1, 3 and 5 selected actions; disjoint rounds 2, 4, 6 and 7 priced them. The same-round minimum is a noise-favoured estimate. Negative savings mean the fixed option was faster.

The portfolio chooses B0, B3 or B5 for an entire query. The first-split oracle chooses default or a forced t/u/v first split and then follows default. Ineligible splits fall back. Timing includes the implementation of each arm. The quality screen requires no lost positive, a certified non-late TOI where available, no more than 1e−6 extra early lead per positive, no added negative hit, and no tolerance relaxation. Older positives have Boolean reference only; their time comparison uses the default output. Screening uses future outcomes.

The screened portfolio selected default on 408, smear on 100 and analytical lookahead on 68 of the 576 test queries. The complete policy set and learned split sequences have different achievable costs. This oracle measures the specified portfolio.

## A separate budget for per-node decisions

Replaying 194,722 recorded analytical decisions reproduced its Boolean, TOI and tolerance for every panel query. Median replay time was 0.811× matched default (range 0.791–0.927), leaving 50.6 ns per taped split. Live analytical lookahead took 1.448× matched default on the same panel. Tape generation was outside timing. The replay assumes exact actions on the teacher trajectory. A model that changes an action can visit different nodes.

The saved CSVs also give each scene, the held-out hard panel, all ten scenes and both oracle definitions. The timer samples and tape batches have different aggregation rules, so their savings should be interpreted separately.
