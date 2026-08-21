# PRISM — Implementation Status

## Verified implementation chain

### Stage 1 — Episode accounting

Implemented and tested in `prism/episode.py`.

### Stage 2 — Decision-value selector instrument

Implemented in `prism/selector.py` from the verified post-M33 research
specification. This is a new faithful implementation of the research contract,
not a claim that an unrecovered historical Step-2 source tree was restored.

It provides:

- bounded observation;
- explicit action space A* / M17 / M33;
- transparent empirical policy rules;
- conservative exact-A* fallback;
- end-to-end decision metadata;
- episode accounting;
- calibration and held-out evaluation scripts.

### Stage 3 — Policy gate

The first calibration/evaluation pass did not produce a rule that met the
conservative promotion criterion. Therefore **no intervention rule was
promoted**.

This is intentional. The selector is not allowed to convert weak evidence into
an adaptive mechanism.

## Release gate

A future intervention policy may only be promoted when:

1. feature acquisition is inside the timing boundary;
2. tuning and evaluation instances are disjoint;
3. paired repetitions are used;
4. the intervention beats A* with a conservative uncertainty check;
5. the gain survives the selector's own observation/decision cost;
6. correctness is unchanged;
7. adversarial workloads do not reveal unacceptable regret;
8. the policy is simpler and more explainable than the evidence it replaces.

Until then, exact A* is the safe deployed decision.
