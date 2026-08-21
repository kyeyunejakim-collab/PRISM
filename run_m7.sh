#!/usr/bin/env bash
set -euo pipefail
PYTHONPATH=. python -m pytest -q
PYTHONPATH=. python - <<'PY'
from prism.experiments import run_m7
p=run_m7(instances_per_family=20,seed=42,output='results/benchmark_m7.json')
print('M7')
for k in ['mean_effective_expanded','mean_oracle_expanded','mean_static_initial_expanded','mean_regret_vs_oracle','mean_regret_vs_static','switch_rate','mean_switches']:
    print(k, p[k])
PY
