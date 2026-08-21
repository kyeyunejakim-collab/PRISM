# PRISM APEX — M33 Controlled Revalidation

## Executive finding

The historical M33 performance claim is **not valid as a clean algorithmic speedup claim**.

The original comparison contained an implementation asymmetry in the timing path: the canonical `astar()` implementation recomputed path depth by walking the parent chain on every expansion, while M33's exact fallback used `exact_astar_with_incumbent()`, which did not perform that per-expansion depth walk. This created a large baseline cost unrelated to the search policy itself.

The original result must therefore remain preserved as an **historical observation**, not as validated evidence of a 34.4% M33 speedup.

## What was changed

`prism/core.py` was corrected so A* carries search depth in the heap state rather than reconstructing depth by traversing the parent chain at every expansion. This removes an unintended O(depth) telemetry cost from the baseline while preserving the reported `max_depth` metric.

No M33 algorithmic rule was changed.

The controlled benchmark `run_m33_controlled.py` was added. It uses:

- identical frozen instances for all methods
- randomized method order per trial
- warm-up runs
- repeated trials
- controller/proposal overhead included in M33 timing
- raw observations retained
- canonical A* after the telemetry correction
- an implementation-matched exact verifier with infinite incumbent as a reference

The historical `results_m33_final.json` was not overwritten.

## Stage-2 controlled result

The first controlled matrix used 10 frozen 100x100 unit-cost Manhattan-grid instances per obstacle regime, repeated 3 times (30 paired runs per regime).

| Regime | Activation | M33 vs fair verifier, mean time | Median | Expansion change | Exact cost |
|---|---:|---:|---:|---:|---:|
| p=0.02 | 10% | -4.48% | +0.28% | -10.0% | 100% |
| p=0.05 | 0% | +0.55% | +1.93% | 0% | 100% |
| p=0.15 | 0% | +6.97% | +3.25% | 0% | 100% |
| p=0.25 | 0% | +7.83% | -2.15% | 0% | 100% |

On the 3 activated p=0.02 trials, M33 was approximately 98.6% faster than the fair verifier. This is a **conditional result with a very small activated sample**, not a general speedup claim.

When M33 abstained, it did not reduce expansions. Its extra work is therefore controller/proposal overhead plus timing variability.

## What happened to the old 0%-activation anomaly?

It largely disappeared after the A* telemetry correction and controlled comparison.

The original audit reported negative runtime changes even when M33 activated 0%. Under the corrected benchmark, the p=0.05, p=0.15 and p=0.25 regimes show no corresponding expansion reduction and generally show small positive M33 overhead.

This strongly supports the interpretation that the historical anomaly was primarily a **measurement/implementation-path artifact**, not an algorithmic M33 benefit.

## What survives

A narrower claim survives:

> When M33 successfully constructs a strict-heuristic-descent path on an eligible unit-cost Manhattan grid, it can supply an optimal incumbent immediately, allowing exact verification to terminate with essentially no search expansion.

For these activations, the proposal reaches the goal with cost equal to the start heuristic, so the incumbent is optimal for the unit-cost Manhattan contract. Exact verification is still retained; the proposal is not trusted for correctness.

## What does not survive

The following claim is retired:

> “M33 produces approximately 34.4% lower total runtime” as a generally valid headline result.

That number came from a benchmark whose baseline implementation and M33 fallback did not have equivalent computational accounting.

## Current research interpretation

M33 is best understood as a **conditional incumbent accelerator with abstention**, not a universal replacement for A*.

The next high-value question is no longer “Can we make M33 faster everywhere?”

It is:

> **Can PRISM predict cheaply and reliably when an intervention like M33 will repay its own cost?**

That question directly tests the proposed deeper contribution: computational decision-making under an intelligence budget.

## Decision

**M33 remains scientifically interesting, but the original APEX performance claim is rejected.**

Do not create M34 yet.

The next research step should measure the quality of M33's activation/abstention decision across a larger independently generated regime matrix, separating:

1. profitable activation,
2. unprofitable activation,
3. correct abstention,
4. missed opportunities,
5. controller cost,
6. regret relative to the best fixed policy.

Only after that should a new mechanism be considered.
