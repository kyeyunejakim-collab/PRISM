# PRISM APEX — M26–M27 RESULTS

## M26 — Graph-level reusable intelligence
Goal-independent graph features were compiled once and reused across multiple arbitrary goals. The mechanism preserved exact shortest-path costs because the learned structural score was only a secondary ordering key.

A preliminary run using the existing A* baseline appeared much faster, but this was discovered to be an instrumentation artifact: the baseline recomputed path depth during expansion while M26 did not. A fair Dijkstra-style baseline was implemented and rerun.

Fair five-graph average:
- baseline time: ~0.0440 s
- M26 total time including field build: ~0.1168 s
- baseline expansions: 57,581
- M26 expansions: 57,423

Therefore M26 reduced expansions by only ~0.27% while increasing total measured runtime substantially.

**Conclusion: rejected.**

## M27 — Rent-or-buy workload policy
M27 estimated a break-even query horizon from one calibration query and chose between repeated baseline search and M25 field construction.

Observed pattern:
- horizon 1: correctly selected rent on all 5 graphs.
- horizons 5 and 10: selected buy on all graphs, but always-buy was still slower on the measured workloads.
- horizon 20: buy was beneficial on average but mixed by graph.
- horizon 50: buy was beneficial on average across the five graphs.

The failure is not simply a bad threshold. The single calibration query is a poor estimator of a future workload whose start states vary.

**Conclusion: rejected as a general decision policy.**

## What survived
A new research problem emerged:

> How should PRISM decide whether to purchase reusable computational intelligence when the future workload is uncertain and the value of that intelligence varies across future queries?

This is a stronger question than "what is the break-even query count?" because it requires uncertainty-aware resource allocation.
