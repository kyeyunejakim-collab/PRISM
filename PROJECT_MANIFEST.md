# PRISM Project Manifest

- Project: PRISM — Problem-space Reasoning & Intelligent Search Methodology
- Verified executable state: Step-1 source state recovered from the supplied package
- Historical project state: Implementation 1 and Implementation 2 are recorded as completed in project history; post-Implementation-2 executable source was not recoverable from the supplied package
- Current verified source additions: `prism/episode.py`, `tests/test_episode.py`
- Test suite: 28 passed
- Scientific source of truth: Python research implementation + stored benchmark evidence
- Correctness anchor: exact A*
- Existing interventions: M17, M33
- Research question: whether computational interventions can be selected economically when decision/intervention/downstream costs are charged to one episode
- Retired claim: historical 34.4% M33 speedup
- Unproven: universal speedup; generally reliable profitability prediction; broad generalization
- Frontend: demonstration layer only
- Test command: `PYTHONPATH=. python -m pytest -q`
- Local demo: `python scripts/server.py`

- Hosted deployment: Cloudflare Worker `prism` via `worker.js` + `wrangler.jsonc`; static assets from `frontend/`; live API at `/api/run`
- Hosted UI controls: Run PRISM, Step Trace, Reset, Professor Mode, Challenge buttons, navigation
