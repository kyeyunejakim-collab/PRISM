# PRISM — Final Research Status

## Current question

> Can PRISM select a search intervention economically when the cost of observing,
deciding, intervening, verifying and completing the search is charged to the
same computational episode?

## What survived

- Exact A* remains the correctness authority.
- M17 remains a useful propose-then-verify comparator.
- M33 remains a narrow strict-descent incumbent proposal.
- The old 34.4% claim is permanently retired.
- Decision value is heterogeneous: A*, M17 and M33 can each win on different
  instances in the stored decision-value experiment.

## What this implementation adds

`prism/selector.py` is the post-M33 decision-value implementation. It provides:

1. a bounded structural observation;
2. explicit decision accounting;
3. a transparent action space of A*, M17 and M33;
4. an empirical-policy interface with a conservative A* fallback;
5. episode-level accounting;
6. machine-readable decision metadata;
7. an offline calibration/evaluation workflow.

No machine-learning model is hidden inside the selector.

## Important result of the new implementation

The supplied calibration/evaluation procedure did **not** earn a validated
intervention rule on the current independent grid workload. The generated
calibration contained 120 instances and the held-out evaluation contained 120
new instances. The conservative rule builder produced zero promoted rules, so
the deployed selector correctly fell back to A* rather than pretending that an
unvalidated rule was profitable.

Held-out evaluation:

- 120 independent instances
- 5 paired repetitions per action
- A*, M17 and M33 measured against the same instance
- PRISM selector measured end-to-end
- oracle selected A* on 58, M17 on 23, M33 on 39 instances
- selector selected A* on all 120 because no rule passed the gate
- median regret: approximately 0.000090 s
- mean regret: approximately 0.000209 s
- mean PRISM-vs-A* change: approximately +0.35%

These numbers are **research observations, not a speedup claim**. They show
that the current transparent policy-learning gate is not yet strong enough to
justify purchasing interventions on this workload.

## Scientific interpretation

This is a successful research outcome, not a failed software build.

The implementation demonstrates the required safety property: PRISM does not
invent a profitable selector merely because the project wants one. When the
evidence is insufficient, it abstains to exact A*.

The next research question is therefore sharper:

> What additional information, workload diversity, or decision timing is needed
> before a selector can identify profitable M17/M33 opportunities without its
> own observation and decision cost erasing the benefit?

That question must be answered experimentally before any learned predictor or
more complex adaptive mechanism is introduced.
