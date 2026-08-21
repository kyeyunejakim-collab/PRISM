# PRISM APEX — M16–M21 Research Record

## M16 — Pay-as-you-go morphology gate (REJECTED)
M16 tested local corridor inspection and conditional macro-edge activation. A single 48-instance larger-grid run appeared promising, but five randomized repeats showed mean wall-clock time **8.70% slower** than a fair A* baseline. The mechanism reduced expansions by only about 0% in the repeated run. It is rejected as a performance contribution.

## M17 — Speculative incumbent via greedy proposal (PROMISING, NOT NOVELTY CLAIM)
M17 tested a propose-then-verify pattern: a cheap greedy search produces an incumbent upper bound, then an exact A* verifier uses that bound. On larger unit-grid cases, five randomized repeats produced about **8.34% lower wall-clock time** and **12.90% fewer expansions** than a fair A* verifier implementation. However, broader weighted cases produced large overhead. This pattern is established in branch-and-bound/anytime search literature; PRISM therefore does not claim novelty for the primitive itself.

## M18 — Broad stress test of M17 (REJECTED AS GENERAL METHOD)
Across unit and heterogeneous weighted grids, M17 averaged about **106% slower** despite only **1.82% fewer expansions**. The mechanism is therefore unsafe as a universal strategy.

## M19 — Ultra-cheap local speculative incumbent (SURVIVING CANDIDATE)
M19 replaces the full greedy proposer with a tiny heuristic-descent proposal. It only activates on shortest-path problems with admissible heuristics and unit edge costs; if the local proposal fails, it falls back to exact A*. On 48 larger unit-grid instances, five randomized repeats showed about **25.39% lower wall-clock time** and **10.16% fewer expansions** than the fair exact-A* baseline. Proposal success was about **29.17%**. On per-regime inspection, the strongest gains occur in easier/moderate grids, while the hardest tested grids naturally abstain.

## M21 — Safe integration on heterogeneous shortest-path suite (SURVIVING, PRELIMINARY)
M19 was evaluated across 60 shortest-path instances from the heterogeneous suite. Across seven randomized repeats, mean wall-clock time was about **27.76% lower** and mean expansions **1.39% lower** than the fair exact-A* baseline. The local proposal activated on about **13.33%** of instances; non-unit weighted cases safely bypassed it. Timing measurements are currently small in absolute terms, so these results are evidence of a promising mechanism, not a final claim.

## Integrity / prior-art note
The idea of obtaining an incumbent upper bound from a heuristic/greedy procedure and then using it for exact search is not new. Branch-and-bound and anytime search literature already uses incumbent solutions and upper bounds to prune search. PRISM's research interest is therefore not the generic propose/verify pattern. The surviving question is narrower: **can an extremely cheap, selectively activated proposal produce enough incumbent value to improve exact search without paying a large metareasoning cost?** This must be compared against established baselines and broader graph families before any novelty claim.

## Next challenge
M22 should test whether the surviving M19 mechanism can be generalized beyond unit grids without becoming expensive. The focus should be on a **proposal-value predictor based on local heuristic geometry**, not another portfolio of full algorithms. If the predictor cannot safely identify profitable cases, the mechanism should be discarded.
