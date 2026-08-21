#!/usr/bin/env bash
set -euo pipefail
PYTHONPATH=. python -m pytest -q
PYTHONPATH=. python - <<'PY'
from prism.experiments import run_m5
p=run_m5(instances_per_family=12,seed=42,output='results/benchmark_m5.json')
print('M5 held-out mean expanded regret:',p['heldout_mean_expanded_regret'])
print('M5 held-out mean overhead:',p['heldout_mean_overhead_s'])
print('memory counts:',p['memory_counts'])
PY
