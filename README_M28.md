# PRISM APEX — M28

## M28 — Uncertainty-aware computational option

M28 tested whether PRISM could use a conservative lower-confidence estimate of future per-query savings to decide whether to purchase reusable search intelligence.

The policy:
1. observes a small prefix of the workload;
2. measures rent-vs-buy differences on those observed queries;
3. estimates uncertainty;
4. buys only if the conservative lower-bound savings over the remaining workload exceeds measured construction cost.

## Result

The experiment did NOT establish a general improvement.

Across 10 workloads of 30 queries:
- mean policy time: ~0.0487 s
- mean best fixed strategy: ~0.0388 s
- mean regret vs best fixed strategy: ~24.94%
- buy rate: 20%

The failure is informative: even uncertainty-aware sampling can be misled when the observed workload prefix is not representative of the remaining workload.

## Conclusion

M28 is rejected as a general policy.

This does NOT mean uncertainty-aware computation is impossible. It means the current workload model is insufficient.

Next research question:
Can PRISM detect workload regime changes and maintain a belief over multiple future workload modes rather than assuming one stationary distribution?

No performance superiority claim is made.
