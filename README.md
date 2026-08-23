# PRISM

**Problem-space Reasoning & Intelligent Search Methodology**

PRISM is an evidence-first research framework studying a simple but difficult
question:

> **Is extra computational intelligence worth the computation required to buy it?**

The current research action space is deliberately narrow: **A*, M17 and M33**.
Exact A* remains the correctness authority. M17 and M33 are interventions that
may provide useful information or incumbents, but neither is trusted to replace
exact verification.

## Current status

The original **34.4% speedup claim is permanently retired**. The project keeps
that failure because it exposed an unfair measurement path and forced the
research to account for the full computational episode.

The current implementation includes a transparent cost-aware selector
instrument in `prism/selector.py`. It uses bounded observation, explicit
decision accounting and a conservative empirical-policy gate. When evidence is
not strong enough, it falls back to exact A*.

The first independent calibration/evaluation did not promote an intervention
rule. That is intentional: PRISM is not allowed to manufacture an adaptive
policy from weak evidence.

## Run

```bash
PYTHONPATH=. python -m pytest -q
```

Build the transparent policy artifact:

```bash
PYTHONPATH=. python scripts/build_selector_policy.py
```

Run the independent evaluation:

```bash
PYTHONPATH=. python scripts/evaluate_selector.py
```

## Evidence boundary

The Python research engine and stored benchmark results are the scientific
source of truth. The frontend is a presentation/demo layer and must never be
used as proof of algorithmic superiority.

## Research integrity

PRISM does not claim universal speedups, universal algorithm superiority,
AGI, or a proven general predictor. Failed experiments and retired claims are
part of the result.

## Hosted demo

The Cloudflare release uses `worker.js` with `wrangler.jsonc` to serve the frontend and a hosted `/api/run` demonstration endpoint. Deploy directly with `npx.cmd wrangler@latest deploy`. The hosted demo is presentation infrastructure; the Python engine and stored benchmark evidence remain the scientific source of truth.
