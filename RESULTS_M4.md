# PRISM APEX — M4 Exploratory Results

## Configuration

- 60 generated instances
- 5 heterogeneous families
- 12 instances per family
- deterministic seed: 42
- 24x24 grid family base
- shortest-path and first-solution objective contracts
- policies: DFS, BFS, A*, Dijkstra, Greedy Best-First
- PRISM: M4 net-value controller + bounded progress pilot

## Aggregate observations

| Family | Mean total PRISM s | Mean controller overhead s | Mean expansion regret |
|---|---:|---:|---:|
| first_blind | ~0.00077–0.00085 | ~0.00019 | 236.9 |
| first_informed | ~0.00019–0.00031 | ~0.00019 | 0.0 |
| unit_informed | ~0.00085 | ~0.00015 | 59.5 |
| weighted_informed | ~0.00086–0.00091 | ~0.00009–0.00011 | 0.0 |
| weighted_zero | ~0.00100–0.00108 | ~0.00008 | 0.0 |

Exact per-instance records are in `results/benchmark_m4d.json` and subsequent reruns should use the same seed/configuration before comparing changes.

## Interpretation

M4 is a negative result for the current controller. It demonstrates that richer sensing does not automatically produce a better meta-algorithm. In particular, early pilot signals can be misleading, and a hand-designed utility model can become confidently wrong.

This is precisely why PRISM remains experimental.

## Decision

Do **not** add CUDA, neural networks, or a larger portfolio yet. First solve the controller's evidence problem.

Next hypothesis:

> Can PRISM learn from completed searches, under strict train/test separation, and use historical evidence to predict when a strategy is worth its own decision cost? If that still fails, investigate stage-aware switching rather than pre-run selection.
