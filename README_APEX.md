# PRISM APEX

## Problem-space Reasoning & Intelligent Search Methodology

PRISM is an experimental adaptive-search research system built around one central constraint:

> **PRISM must pay for its own intelligence.**

The final APEX mechanism, M33, is a self-abstaining exact-search accelerator. It attempts a strictly heuristic-descending incumbent proposal only on eligible exact shortest-path workloads. If the proposal cannot continue by strict descent, PRISM immediately abstains. If the proposal reaches the goal, its cost becomes an incumbent upper bound for exact A* verification.

The proposal is never trusted for correctness.

### Research lineage

M1–M13 established that meta-selection, richer probing, experience memory, VOI, racing and hard budgets can improve decision quality without necessarily improving total runtime.

M14–M16 established that changing search representation can reduce search work while losing to preprocessing cost.

M17–M21 established the surviving idea of a very cheap speculative incumbent.

M22–M28 tested learned value prediction and amortized reusable intelligence, exposing instability, accounting problems and workload uncertainty.

M31–M32 reset the project around execution-cost measurement and demonstrated that expansion count is not equivalent to runtime.

M33 converts that lesson into the current APEX mechanism: **bounded intelligence + explicit abstention + exact verification + total-cost accounting**.

### Integrity

- Failed milestones remain documented.
- Online decisions never receive oracle counterfactual results.
- Exact shortest-path contracts are preserved.
- GPU/CUDA claims are not made without measured evidence.
- Established search mechanisms are not presented as novel merely because PRISM combines them.
