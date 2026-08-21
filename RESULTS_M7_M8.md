# PRISM APEX — M7/M8 Research Record

## M7 — Trajectory-aware continuation value

### Question
Can PRISM decide *during* a search whether the current policy is still worth continuing, instead of paying a large pre-search selection cost?

### Design
M7 implemented resumable DFS/BFS/Greedy first-solution engines. The controller observes trajectory progress and can purchase a small counterfactual shadow run only when the active trajectory appears stalled. A switch is allowed only when estimated marginal gain exceeds an explicit switch penalty.

### Result
On the current 60-instance first-solution heterogeneous benchmark:

- Mean effective expansions: **337.875**
- Mean static-initial-policy expansions: **338.375**
- Mean oracle-best expansions: **139.850**
- Mean regret vs oracle: **198.025 expansions**
- Mean regret vs static initial: **-0.500 expansions**
- Switch rate: **0%**

### Interpretation
The current continuation-value signal did not trigger switches. This is a useful negative result: the tested trajectory feature is not sufficiently discriminative to justify intervention. PRISM must not manufacture switching merely to appear adaptive.

### Decision
**M7 controller rule rejected as insufficiently informative.** Keep the resumable engine as infrastructure, but do not claim adaptive switching benefit.

---

## M8 — Amortized intelligence / zero-probe fast path

### Question
Can experience make PRISM's intelligence cheap enough to pay for itself over a stream of related instances?

### Design
M8 introduced a low-cost instance signature and an experience memory. If prior chosen-policy-only experience produced a sufficiently strong prediction, PRISM could skip its structural probe and run the predicted policy directly.

### Result on the 150-instance heterogeneous stream

- Held-out fast-path rate: **65.33%**
- Mean fast-path total time: **0.0015395 s**
- Mean cold PRISM total time: **0.0007541 s**
- Mean time delta: **+0.0007854 s**
- Mean expansion delta: **-8.96 expansions**

### Interpretation
M8 improved search work but **did not improve wall-clock performance** on this small Python workload. The reduction in expansions did not repay controller/measurement overhead.

### Decision
**M8 fast path rejected as a performance improvement on the current benchmark.** It remains an interesting direction for larger, more expensive search workloads where expansion cost dominates controller overhead.

---

# Current research conclusion

M5 demonstrated that chosen-policy-only experience can improve decision quality on held-out instances. M6 showed that aggressively compressing that experience can destroy useful information. M7 failed to find a sufficiently informative online switching signal. M8 reduced search work but failed to amortize meta-computation in wall-clock time.

This narrows the research problem:

> PRISM's central challenge is no longer merely selecting a better search policy. It is discovering **when additional computational intelligence has positive net value**, and doing so with signals that are cheap, reliable, and generalizable.

No CUDA implementation has been added merely for appearance. No performance claim is made for GPU execution until a measured workload demonstrates that GPU work can repay transfer, launch, synchronization, and implementation costs.
