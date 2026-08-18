# PRISM APEX — RESEARCH STATUS

## Current milestone: M28 — REJECTED AS A GENERAL POLICY

PRISM is an experimental adaptive-search research platform. It is not currently proven superior to strong static baselines and makes no novelty claim for established search primitives.

### Current strongest surviving candidate
M19/M21: a very cheap local speculative incumbent can sometimes reduce exact A* work and total runtime on suitable shortest-path workloads. Preliminary results require larger-scale and external-hardware validation.

### M26–M28
- M26: graph-level reusable intelligence — rejected after fair instrumentation.
- M27: single-calibration rent-or-buy policy — rejected because future workload was not represented by one calibration query.
- M28: uncertainty-aware rent-or-buy policy — rejected after 10 workload experiments; mean regret versus the best fixed strategy was ~24.94%.

### M28 lesson
Uncertainty estimation alone is not sufficient when the workload distribution can shift between the observed prefix and the remaining queries.

### Integrity rules
- No oracle information enters online decisions.
- No unchosen-policy outcome enters experience memory.
- Oracle results are evaluation-only.
- Failed milestones remain documented.
- CUDA/GPU use is optional and evidence-driven.
- Established mechanisms are not presented as novel without prior-art analysis.
- Benchmark instrumentation must be audited for fair accounting.
