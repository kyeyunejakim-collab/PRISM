# PRISM APEX — M32

M32 is the native execution audit following M31's search-cost decomposition.

## Build

```bash
g++ -O3 -march=native -std=c++17 m32_native.cpp -o m32_native
```

## Run

```bash
./m32_native results_m32_native.csv
```

## Scope

160 matched native runs:
- sizes: 100, 200, 300, 500
- obstacle probabilities: 0.05, 0.15, 0.25, 0.40
- seeds: 0–4
- algorithms: BFS and A*

M32 does **not** claim that PRISM currently beats a baseline. It establishes that node/expansion reduction and wall-clock improvement can diverge substantially, motivating execution-cost-aware PRISM design.
