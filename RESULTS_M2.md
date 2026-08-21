# PRISM APEX — Milestone 2 Exploratory Result

## Configuration
- 80 generated grid instances
- 4 structural tiers
- 20 instances per tier
- deterministic seed: 42
- unit-cost movement
- shortest-path objective
- admissible Manhattan heuristic
- baselines: DFS, BFS, A*
- PRISM controller: adaptive two-stage probe

## Observed means

| Policy | Mean expanded | Mean elapsed (s) | Mean peak frontier | Mean solution cost |
|---|---:|---:|---:|---:|
| DFS | 95.125 | 0.0000726 | 52.625 | 52.3 |
| BFS | 175.638 | 0.0000698 | 14.175 | 27.0 |
| A* | 128.650 | 0.0001873 | 19.688 | 27.0 |
| PRISM | 128.650 | 0.0002619 | 19.688 | 27.0 |

## Decision quality
- PRISM selected A* on 80/80 instances.
- Eligible expansion-oracle agreement: 92.5%.
- Mean expanded-node regret: 0.
- Mean expanded-node regret ratio: 0.0.

## Interpretation
The controller corrected the M1 objective failure: it no longer treats DFS as equivalent to an optimal shortest-path solver when the problem contract explicitly requires shortest paths and the heuristic is declared admissible.

However, PRISM remains slower than A* in this workload because the benchmark instances are small and A* is already consistently the strongest eligible baseline. This is a **negative net-value result**, not a victory claim.

The next milestone should therefore target benchmark diversity and controller economics. PRISM must encounter regimes in which its decision can change the outcome enough to repay the cost of sensing and deciding.
