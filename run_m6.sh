#!/usr/bin/env bash
set -euo pipefail
PYTHONPATH=. python -m pytest -q
PYTHONPATH=. python - <<'PY'
from prism.experiments import run_m6
p=run_m6(instances_per_family=12,seed=42,output='results/benchmark_m6.json')
print('M6 heldout regret:',p['heldout_mean_expanded_regret'])
print('M6 heldout accuracy:',p['heldout_policy_accuracy'])
print('memory counts:',p['memory_counts'])
PY
