# PRISM Research Status

## Current position
The historical M33 34.4% runtime claim is retired. Controlled revalidation identified an implementation asymmetry in baseline A* telemetry: per-expansion parent-chain depth measurement was not shared by M33's exact fallback.

## What survives
M33 remains a conditional-incumbent mechanism. On eligible unit-cost Manhattan grids, a strict heuristic-descent proposal that reaches the goal supplies an optimal incumbent; exact verification then terminates without search expansion.

## Selectivity study
A repeated paired study across 100x100 unit-cost Manhattan grids (20 frozen instances × 3 repeats per regime) found:

| obstacle p | activation | activated mean time vs fair | abstained mean time vs fair |
|---:|---:|---:|---:|
| 0.005 | 75% | -97.30% | -10.77% |
| 0.010 | 55% | -97.57% | -5.84% |
| 0.020 | 40% | -97.34% | +7.94% |
| 0.030 | 15% | -98.19% | +8.47% |
| 0.050 | 15% | -98.05% | +0.66% |
| 0.080 | 0% | n/a | +7.09% |

These are empirical paired observations, not a universal speedup claim. The activated sample is small in the denser regimes and wall-clock results are noisy when M33 abstains.

## Interpretation
The evidence supports a narrow statement: successful M33 activations are strongly associated with large reductions in exact-search work because the incumbent is optimal under the contract. It does not yet establish that PRISM can generally predict the economic value of arbitrary intelligence interventions.

## Research freeze decision
Freeze M33 as the current research core. Further work should be framed as a new research stage only if it adds a genuine contribution to value-of-intervention prediction, regret minimization, or generalization beyond the current grid contract.
