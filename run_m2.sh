#!/usr/bin/env bash
set -euo pipefail
python -m pytest -q
python -m prism.cli benchmark --instances 20 --seed 42 --output results/benchmark_m2.json
