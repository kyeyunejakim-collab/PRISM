# PRISM APEX — Milestone 1 Exploratory Result

This result is a development checkpoint, not a publication-grade benchmark.

## Configuration

- 40 generated grid instances
- 4 structural tiers
- 10 instances per tier
- deterministic seed: 42
- unit-cost movement
- policies: DFS, BFS, A*, PRISM

## Observed means

| Policy | Mean expanded | Mean elapsed (s) | Mean peak frontier | Mean solution cost |
|---|---:|---:|---:|---:|
| DFS | 96.3 | 0.0000846 | 52.8 | 50.0 |
| BFS | 175.45 | 0.0000832 | 14.1 | 27.0 |
| A* | 129.7 | 0.0002150 | 19.1 | 27.0 |
| PRISM | 129.7 | 0.0002872 | 19.1 | 27.0 |

PRISM selected A* on all 40 instances.

## Interpretation

This does **not** show that PRISM is better. In fact, this first implementation exposes a research problem: PRISM's probe and decision overhead makes the controller slower than simply running A* on this workload, even though it selects A* consistently.

That is a valuable failure mode. It directly tests the project rule:

> PRISM must pay for its own intelligence.

The next implementation should investigate whether a cheaper probe, better utility model, or a different adaptation mechanism can produce positive net value on regimes where the baselines genuinely differ. It should also include multi-objective evaluation so that solution quality is not conflated with expansion count or wall-clock time.
