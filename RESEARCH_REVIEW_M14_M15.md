# PRISM APEX — M14/M15 Research Review

## Decision
M14/M15 should not yet be presented as a novel superior algorithm.

Research on adaptive search, branch-and-bound search ordering, branching, pruning, and learned node selection is already substantial. In particular, learning search order in branch-and-bound has been studied for years, and modern work continues to investigate adaptive policy selection. Therefore PRISM's defensible contribution cannot simply be “adaptive search” or “learned selection.”

The M14/M15 distinction is that PRISM changes the *representation* of the search space and explicitly charges the transformation cost. The experiments show that this can reduce expansions while still losing in wall-clock time.

## Current strongest evidence
1. Structural corridor compression preserved shortest-path cost on all tested M14/M14b/M15 instances.
2. Eager compression reduced expansions when activated but generally paid too much preprocessing cost.
3. Lazy compression reduced expansions and was near break-even on the heterogeneous suite, but did not establish robust speed superiority.
4. Chosen-action-only structural learning selected compression selectively, but still had positive mean time regret on held-out instances.

## Research rule
Do not add complexity merely to recover a benchmark. The next mechanism must have a clear cost model and a reason to be cheaper than M14/M15.
