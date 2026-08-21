# PRISM APEX — FINAL RESEARCH AUDIT

## 1. What was audited

The complete available PRISM milestone record was reviewed from M1 through M32. Existing executable experiments from M9–M28 and M31 were rerun where available, M32 was rebuilt/rerun natively, and the current codebase was regression-tested after M33.

Final regression state:

- **22/22 tests passed**.
- M32 native benchmark completed successfully with **160 runs / 80 matched BFS-vs-A*** cases.
- No correctness regression was introduced by M33.

## 2. Milestone disposition

| Stage | Research question | Disposition |
|---|---|---|
| M1–M2 | Can a meta-controller choose among basic search policies? | Rejected as net-speedup approach; controller cost dominated small workloads. |
| M3–M4 | Can richer sensing/probing improve policy selection? | Rejected; richer sensing did not reliably repay itself. |
| M5 | Can chosen-policy experience improve decisions? | Survived as evidence about learning, but not as self-financing runtime mechanism. |
| M6 | Can compressed regime memory make experience constant-time? | Rejected; decision quality fell. |
| M7 | Can trajectory continuation value trigger useful online switching? | Rejected; signal was not discriminative enough. |
| M8 | Can experience create a zero-probe fast path? | Rejected on current wall-clock evidence. |
| M9–M13 | Can scale gating, abstention, VOI, racing, or hard budgets solve controller economics? | Rejected as general solutions. |
| M14 | Can PRISM change search-space representation? | Technically correct but transformation cost did not repay itself. |
| M15 | Can learned representation selection make M14 worthwhile? | Rejected as end-to-end winner. |
| M16 | Can morphology-aware corridor intervention improve search? | Rejected as a general performance method. |
| M17 | Can a cheap proposer supply an incumbent to exact verification? | Promising pattern, but established in prior search literature and not general. |
| M18 | Does the full greedy proposer generalize? | Rejected; weighted workloads exposed large overhead. |
| M19 | Can an ultra-cheap local proposal retain incumbent value? | Strong surviving mechanism; selective and exactness-preserving. |
| M20–M21 | Can M19 be safely integrated across heterogeneous shortest-path workloads? | Survives as a conditional candidate; requires careful timing interpretation. |
| M22 | Can proposal value be learned from local geometry? | Not accepted; activation/value prediction was unstable. |
| M23 | Can learned tie-breaking reduce search work without changing A* optimality? | Exact, but feature overhead outweighed search savings. |
| M24 | Can compiled tie-break fields remove repeated feature cost? | Search work fell sharply, but compilation cost dominated single-query workloads. |
| M25 | Can reusable intelligence be amortized across query streams? | Surviving systems direction; promising only when workload reuse is sufficient. |
| M26 | Can graph-level reusable intelligence generalize across goals? | Rejected after fair accounting; tiny expansion reduction did not repay field construction. |
| M27 | Can a single calibration query decide rent-vs-buy? | Rejected; future workload uncertainty broke the policy. |
| M28 | Can uncertainty-aware rent-vs-buy solve distribution shift? | Rejected; regret remained high against the best fixed strategy. |
| M29–M30 | No surviving standalone implementation in supplied repository. | Treated as research gap rather than invented evidence. |
| M31 | Where does search computation actually cost time? | Diagnostic success; established that node reduction and runtime reduction are different objectives. |
| M32 | Can native instrumentation expose execution-cost composition? | Diagnostic success; strengthened the execution-aware research direction. |
| M33 | Can the strongest surviving idea become narrow, exact, self-abstaining and bounded? | **Accepted as current APEX mechanism.** |

## 3. What PRISM APEX actually is

PRISM APEX is not defined as “A* plus a trick.”

Its defining research principle is:

> **PRISM may purchase additional intelligence only when that intelligence has a bounded, evidence-backed path to paying for itself; otherwise it must abstain and execute the exact baseline.**

The final mechanism embodies this through:

- strict eligibility contracts,
- extremely cheap local reasoning,
- bounded monotone proposal behaviour,
- explicit abstention,
- exact verification,
- no oracle information in online decisions,
- and measurement of total execution rather than search work alone.

## 4. Why M31/M32 changed the project

Earlier milestones optimized expansions. M31/M32 demonstrated that this is not equivalent to optimizing runtime.

A* can expand far fewer nodes than BFS while still taking longer because heuristic calls, priority-queue operations, duplicate handling and other execution costs matter.

This forced the final PRISM design away from “more intelligence” and toward **economically justified intelligence**.

## 5. M33 final evidence

### Exactness
Across the final M33 audit matrix, returned shortest-path cost matched the exact baseline in **100% of tested cases**.

### Selectivity
M33 does not activate indiscriminately. On the broad heterogeneous suite it activated on only about **1%** of cases.

### Strong regime
On 30 independently generated 100x100 unit-cost cases at obstacle probability 0.02:

- expansions: approximately **33.40% lower**;
- measured total runtime: approximately **34.40% lower**;
- activation: **33.3%**;
- exact-cost preservation: **100%**.

### Adversarial/transition regimes
At denser obstacle levels the strict-descent proposal frequently abstains. This is not a failure to hide; it is part of the design. PRISM refuses to pay for a speculative path when the local evidence does not produce a complete monotone route.

## 6. What cannot honestly be claimed

PRISM APEX has **not** been proven superior to all search algorithms, all graph classes, all hardware, or all workloads.

The supplied research platform is still primarily a synthetic-grid experimental system.

The M32 benchmark does not establish hardware-counter bottlenecks, GPU superiority, or general graph superiority.

M33's strongest measured advantage is conditional on a workload regime where a monotone heuristic route exists often enough for the proposal savings to dominate its cost.

No novelty claim is made for the generic propose-then-verify pattern, learned search ordering, or reusable preprocessing in isolation.

## 7. The professor-level contribution

The strongest story is therefore not:

> “I invented a faster A*.”

It is:

> **“I built an experimental methodology that repeatedly challenged its own assumptions, retained failed experiments instead of hiding them, discovered that search-work reduction and execution-time reduction are different objectives, and used that discovery to construct an exact adaptive mechanism that knows when to spend computation and when to abstain.”**

That is the part of PRISM that should invite the professor to ask who built it and why the student thought about the problem this way.

## 8. APEX stopping rule

The current project should stop adding mechanisms merely to increase the milestone number.

A new milestone should be opened only if it can attack one of these unresolved scientific questions:

1. Does M33 generalize beyond grids?
2. Can native implementation reduce proposal overhead enough to enlarge the profitable regime?
3. Can the self-financing rule be learned without leaking counterfactual information?
4. Can execution-cost sensing be made hardware-aware without making the controller more expensive than the work it saves?
5. Does the mechanism survive independent hardware and independently generated benchmark families?

Until one of those questions produces a materially stronger result, **APEX is the correct stopping point for the current research cycle.**
