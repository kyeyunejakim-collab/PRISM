# PRISM APEX — M22–M25 Research Record

## M22 — Predictive selective speculation (PROMISING, NOT PROVEN)
M22 trains a small offline regression model to predict **expansion savings** from the M19 ultra-cheap local proposal using proposal-free local geometry features. At deployment it can abstain and fall back to exact A*. The model never sees counterfactual results during deployment.

A five-repeat 100-instance-per-repeat experiment on 40x40 heterogeneous/unit grids showed:
- aggregate mean expansion change: about **-32.38 expansions**
- aggregate mean wall-clock change: about **-1.47 ms**
- but activation was unstable across repeats (0%, 17%, 0%, 64%, 0%).
This is therefore **not accepted as a general performance contribution**. The instability is itself a finding: local geometry alone is not a reliable value predictor.

## M23 — Exactness-preserving learned tie-breaker (RESEARCH CANDIDATE)
M23 asks a different question: instead of changing A*'s admissible primary ordering, can PRISM learn a cheap **secondary ordering** among equal-f-value nodes? The learned score predicts path affinity from offline training instances.

Critical invariant:
> `f = g + h` remains the primary key. The learned score is only a tie-breaker.

Therefore the returned optimal cost matched the exact A* baseline in the tested suite. Five repeats reduced expansions by about **134 nodes on average**, but runtime increased by about **1.59 ms** because feature computation was too expensive.

This establishes an important design principle:
**algorithmic work can fall while system work rises.**

## M24 — Compiled tie-break field (PROMISING SYSTEMS DIRECTION)
M24 precomputes the learned static node score once, replacing repeated feature extraction with array lookup. Single-query experiments still paid an upfront compilation cost, so M24 was not accepted as a single-query winner.

## M25 — Amortized goal-conditioned search field (SURVIVING RESEARCH DIRECTION)
M25 asks a more systems-oriented question:
> If many shortest-path queries share the same graph and goal, can PRISM pay the learning/compilation cost once and amortize it across the query stream?

On five 60x60 graph experiments with 20 starts per graph:
- exact-cost mismatches: **0**
- per-query search time was lower on every tested graph
- compiled field creation was about 10–12 ms per graph
- estimated break-even query counts were approximately **12.5, 24.5, 13.6, 17.0, 17.2** queries for the five graphs.

The aggregate 20-query run was approximately **9.1% lower total measured runtime** after including field construction.

This is preliminary because the benchmark is synthetic and Python timing is small-scale. It is not a final performance claim.

## Why M25 is interesting
M25 changes the unit of optimization from:
> "make one query faster"

to:
> **"make a stream of related queries cheaper by amortizing search intelligence."**

That opens a new PRISM research axis:
**intelligence as an amortizable computational asset.**

## Novelty discipline
Learned node selection/tie-breaking, learning-to-search, branch-and-bound policy learning, and graph preprocessing are established research areas. PRISM therefore makes no novelty claim from these primitives alone. Recent literature includes learned node selection and branching with RL/GNNs and transformer-based branching, so any eventual novelty must be demonstrated at the level of a specific mechanism, integration, or experimentally validated property rather than "using learning for search." citeturn0search4turn0search5turn0search10

## M26 challenge
The next investigation should attack the **amortization boundary**:
1. Can a reusable PRISM field be built from graph-only features and reused across many goals?
2. Can goal-conditioned updates be incremental rather than full recompilation?
3. Can the field be generated in parallel?
4. Can CUDA/GPU computation make field construction cheap enough to reduce the break-even query count?
5. Can PRISM automatically choose between plain A*, M19 speculation, M25 field reuse, or GPU field construction based on expected query volume?

CUDA remains optional and evidence-driven.
