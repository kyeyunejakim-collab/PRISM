# PRISM APEX — M14 Search-Space Intelligence

## Research status
Experimental. No superiority claim is made.

## Question
Can PRISM improve search by changing the representation of the search space rather than repeatedly selecting among existing search algorithms?

## M14a: eager structural compression
A lossless transformation contracts maximal two-neighbor corridors into macro-edges. Edge costs are exact sums, preserving shortest-path cost. The controller activates only from topology statistics and never sees baseline outcomes.

On the 60 shortest-path instances in the heterogeneous suite (seed 42, 20 instances/family):

- activation rate: 6.67%
- mean expansion change: -4.68 expansions
- activated mean expansion change: -70.25 expansions
- shortest-path cost preservation: 100%
- mean wall-clock change: +0.000226 s
- activated mean wall-clock change: +0.000818 s

**Verdict: rejected as an end-to-end speedup.** Structural compression can remove search work, but eager construction costs too much on these workloads.

## M14b: lazy structural compression
The representation is changed only when A* reaches a region that can be traversed as a corridor. Macro-edges are cached locally. This tests whether the overhead can be amortized by paying only for reached structure.

On the 90 shortest-path instances in the heterogeneous suite (seed 42, 30 instances/family):

- shortest-path cost preservation: 100% (all tested instances)
- mean expansion change: see `results/benchmark_m14_lazy.json`
- mean wall-clock change: see `results/benchmark_m14_lazy.json`

The lazy mechanism produced cases where search time improved and cases where it worsened, so it is **not yet a general win**.

## Why this matters
M14 changes the research object. PRISM is no longer only a meta-selector. It can be treated as a system that adapts the *representation* through which a search algorithm operates.

The experiment also exposes a key constraint: reducing expansions is insufficient. The representation transformation must pay for itself in total runtime.

## Prior-art caution
Search/branching/pruning adaptation is already a mature research area, and learned search ordering has been studied for branch-and-bound. Therefore M14 is not claimed novel merely because it adapts search-space structure. The potentially defensible contribution must come from a specific, measurable, evidence-gated representation mechanism and its net computational economics. citeturn0search1turn0search2

## Next research question
The strongest next step is not adding another algorithm. It is to determine whether PRISM can **predict when a structural representation change will repay its own transformation cost**, using only information available before/during the affected search.
