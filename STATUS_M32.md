# PRISM APEX — M32 STATUS

## M32 — Native Execution & Bottleneck Audit

M32 follows M31's rule: do not invent another controller until the execution cost of the baseline is understood on a native implementation.

### What changed
- Rebuilt BFS and A* benchmark in C++17.
- Compiled with `-O3 -march=native`.
- Used the same generated grid for BFS and A* on every seed.
- Regenerated until the start/goal pair produced a non-trivial reachable workload.
- Instrumented expansions, generated nodes, neighbor enumeration, heuristic evaluations, queue/heap pushes/pops, duplicate checks/hits, and successful relaxations.
- Tested 4 grid sizes (100, 200, 300, 500), 4 obstacle probabilities (0.05, 0.15, 0.25, 0.40), and 5 seeds: 160 algorithm runs.

### Key observation
A* consistently reduces search work on the connected grid workloads, but this does **not** guarantee lower wall-clock time.

Across the 80 matched A*/BFS cases:
- A* was faster in 46.25% of cases.
- Mean A*/BFS wall-time ratio was ~1.67x.
- Mean A*/BFS expansion ratio was ~0.47x.

Representative means:
- 300x300, obstacle p=.25: A* ~1.50 ms / 17,367 expansions; BFS ~1.84 ms / 53,650 expansions.
- 500x500, obstacle p=.15: A* ~4.86 ms / 60,430 expansions; BFS ~4.58 ms / 212,451 expansions.
- 100x100, obstacle p=.05: A* ~0.31 ms / 2,325 expansions; BFS ~0.20 ms / 9,505 expansions.

### Interpretation
The experiment strengthens M31's central finding: search-work reduction and execution-time reduction are different objectives. A* can explore roughly half as many states while still losing wall-clock time because priority-queue and heuristic overhead can dominate on some regimes.

This suggests PRISM should eventually reason about **computational cost composition**, not node count alone.

### Important limitations
- Timing resolution is still small on some easy/blocked cases; these need larger/repeated native workloads before strong claims.
- The benchmark uses synthetic grids, not general graphs.
- This environment does not expose CUDA/nvcc, so no GPU claim is made.
- Hardware performance counters such as cache misses and branch mispredictions were not established; M32 therefore does not claim a specific hardware bottleneck.

### Decision
M32 is a **diagnostic success, not a PRISM superiority result**.

The next research step is to instrument the native implementation with more reliable phase-level timing and, where available, hardware counters. Only then should PRISM attempt execution-strategy selection.
