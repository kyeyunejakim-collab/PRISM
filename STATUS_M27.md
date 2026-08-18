# PRISM APEX — STATUS AFTER M27

## M26 — Graph-level reusable intelligence
M26 built a goal-independent structural field (degree, neighbor-degree statistics, local variance) and reused it across arbitrary goals. Exactness was preserved by keeping the A*/Dijkstra primary ordering intact and using the field only as a secondary key.

Initial results looked strongly positive, but audit revealed the baseline implementation had non-comparable instrumentation. A fair Dijkstra-style baseline was then implemented for the arbitrary-goal benchmark. Under the fair baseline, M26 was slower despite a small reduction in expansions.

**Verdict: REJECTED as a performance contribution.**

Important finding: reusable graph-level information is not useful merely because it is reusable. If its scoring overhead exceeds the work it saves, the system loses.

## M27 — Rent-or-buy workload policy
M27 reframed M25 as a workload economics problem. PRISM estimates whether paying the field-construction cost is justified by an expected query horizon.

The first implementation used one calibration query to estimate break-even. It correctly chose "rent" for horizon 1, but overcommitted to "buy" at horizons 5–10 on the tested workload because a single calibration query was not representative of varying starts.

At horizon 20–50, the amortized field could become beneficial on average, but the decision rule was still not reliable enough to claim superiority.

**Verdict: REJECTED in current form.**

### New research finding
The economics of reusable search intelligence depend on **workload uncertainty**, not merely query count. A correct controller needs to reason about the distribution of future queries and uncertainty in the benefit estimate.

## Research integrity
- No M26 performance claim is accepted.
- M27 is explicitly recorded as a failed decision-policy experiment.
- The arbitrary-goal M26 benchmark uses a goal-independent zero heuristic to avoid reusing a heuristic table for the wrong goal.
- Counterfactual results remain evaluation-only.
- CUDA remains optional.

## Next challenge: M28
Do not simply improve the break-even threshold. Investigate whether PRISM can treat preprocessing as a **real option** under uncertain future workload: buy intelligence only when the expected future value, uncertainty, and opportunity cost justify it. Compare fixed-threshold, sample-based, and uncertainty-aware policies under adversarial workload horizons.
