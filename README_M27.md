# PRISM APEX — M27 Package

This package continues the PRISM research program through M27.

The central principle remains:

> PRISM must pay for its own intelligence.

M26 and M27 are deliberately included even though they were rejected. Their failures exposed an important limitation: preprocessing economics depend on workload uncertainty and representativeness, not just the nominal number of future queries.

## Run

```bash
PYTHONPATH=. python run_m26.py
PYTHONPATH=. python run_m27.py
PYTHONPATH=. pytest -q
```

## Current next question
M28 will investigate uncertainty-aware "real option" style decisions for purchasing search intelligence. It will compare fixed thresholds, sample-based estimates, and uncertainty-aware policies against adversarial workloads.
