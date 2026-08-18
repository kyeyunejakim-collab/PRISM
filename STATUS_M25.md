# PRISM APEX — STATUS AFTER M25

## Current thesis under investigation
PRISM is no longer being treated as merely an algorithm selector. The strongest surviving direction is **selective and amortized computational intelligence**: spend a small amount of computation to create reusable information only when the future workload can repay that cost.

## Surviving candidates
- M19: ultra-cheap local speculative incumbent — promising on selected unit-grid regimes, not universal.
- M25: amortized goal-conditioned learned search field — promising for repeated-query workloads.

## Rejected / not yet proven
M1–M18 and M20–M24 contain rejected, mixed, or preliminary mechanisms. See the milestone result files.

## Non-negotiable research rules
1. Exactness must be preserved whenever the problem contract requires an optimal solution.
2. Oracle/counterfactual information is evaluation-only and never available to deployed controllers.
3. Total cost matters: preprocessing + controller + search + synchronization + transfer.
4. Fewer expansions alone do not constitute a performance win.
5. CUDA/GPU is optional and must earn its place experimentally.
6. No novelty claim is made without prior-art review.
7. Negative experiments remain in the repository.

## Next challenge: M26
Investigate reusable graph-level intelligence, incremental goal-conditioned fields, and whether parallel construction (CPU/GPU) changes the economics enough to matter.
