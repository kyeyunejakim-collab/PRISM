# PRISM — JAKIM.K FINAL Release Status

## Release identity

**JAKIM.K FINAL** is the strongest verified executable PRISM package produced in
this implementation cycle.

## What is included

- M1–M33 research history and evidence
- exact A*, M17 and M33 implementations
- verified episode-level cost accounting
- the new transparent cost-aware selector instrument
- calibration and held-out evaluation scripts
- automated tests
- research and implementation status documents
- professor-facing documentation
- frontend demonstration layer

## Current scientific boundary

The post-M33 question is whether PRISM can economically select among A*, M17
and M33 when observation, decision, intervention, verification and remaining
search are charged to the same episode.

The first fresh selector calibration did not promote an intervention rule. The
selector therefore falls back to exact A* rather than making an unsupported
claim of adaptivity.

The original 34.4% claim remains permanently retired.

## Verification

```text
PYTHONPATH=. python -m pytest -q
28 passed
```

The selector calibration and independent evaluation were also executed during
release preparation and their machine-readable results are stored in
`results/`.

## Integrity boundary

No ML model, neural network, reinforcement learning system, GPU mechanism,
new unverified search primitive or fabricated performance claim is included.
