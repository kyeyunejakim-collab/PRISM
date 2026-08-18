# Architecture

PRISM is intentionally split into three layers without duplicating the research core.

- `prism/` — actual search algorithms, M33 and benchmark infrastructure.
- `tests/` — correctness and contract tests.
- `results/` — stored raw experiment outputs.
- `docs/` — research interpretation and deployment notes.
- `frontend/` — browser experience; conceptual imagery is clearly labeled and never used as algorithmic telemetry.
- `scripts/server.py` — thin local deployment/API adapter that invokes the actual engine.

The browser does not invent metrics. `/api/run` executes a real graph instance and returns observed decision, runtime, expansion, cost and a computation-derived visualization trace.
