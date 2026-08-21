#!/usr/bin/env bash
set -euo pipefail
PYTHONPATH=. python -m pytest -q
PYTHONPATH=. python - <<'PY'
from prism.experiments import run_m8
p=run_m8(instances_per_family=30,seed=42,output='results/benchmark_m8.json')
print('M8')
for k in ['heldout_fast_path_rate','heldout_mean_fast_total_s','heldout_mean_cold_total_s','heldout_mean_time_delta_s','heldout_mean_expanded_delta']:
 print(k,p[k])
PY
