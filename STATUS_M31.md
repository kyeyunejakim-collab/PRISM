# PRISM APEX — M31 STATUS

## M31 — Search Cost Decomposition

M31 temporarily stops inventing new controllers and profiles where search time is actually spent. The goal is to distinguish algorithmic work from execution overhead before introducing further adaptive mechanisms or CUDA.

### Instrumented dimensions
- node expansions / generations
- neighbor enumeration
- heuristic evaluations
- heap/queue operations
- duplicate-state checks and hits
- peak frontier
- wall-clock time
- native-vs-interpreted implementation boundary

### Preliminary benchmark
50 profiles: A* and BFS across 5 graph regimes, 5 seeds each.

Representative means:
- 100x100, p=.05: A* 62.38 ms / 9,016 expansions; BFS 33.71 ms / 9,526 expansions.
- 100x100, p=.25: A* 22.86 ms / 3,918 expansions; BFS 26.55 ms / 7,525 expansions.
- 150x150, p=.20: A* 67.35 ms / 10,994 expansions; BFS 62.39 ms / 18,034 expansions.

### Interpretation
The data shows that node count alone is not a reliable proxy for runtime. A* can expand dramatically fewer nodes yet lose wall-clock time on some regimes. Priority-queue and heuristic work are therefore first-class execution costs. On denser 100x100 instances, A*'s reduction in search work becomes large enough to outweigh more expensive control; on sparse instances the opposite can happen.

This is not a PRISM win. It is a measurement finding and a basis for the next architecture.

### Critical limitation
Python-level instrumentation adds overhead and cannot establish hardware-level bottlenecks. M31 therefore does not claim cache misses, branch misprediction, memory bandwidth, or GPU suitability. Those require native profiling and, for GPU questions, actual CUDA hardware.

### Research decision
Do not add another search selector yet. First build a native execution profiler and regime matrix that can classify a workload as primarily:
1. search-work dominated,
2. priority-queue/control dominated,
3. memory/state-management dominated, or
4. heuristic/feature dominated.

Only after this classification is validated should PRISM choose an execution representation.
