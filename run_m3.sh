#!/usr/bin/env bash
set -euo pipefail
python -m pytest -q
python -m prism.cli smoke
python - <<'PY'
from prism.experiments import run_m3
p=run_m3(instances_per_family=12,seed=42,output='results/benchmark_m3.json')
print('M3 complete')
print(p['summary'])
print('selection_counts',p['selection_counts'])
print('mode_counts',p['mode_counts'])
PY
