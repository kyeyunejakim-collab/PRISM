# PRISM APEX — M15 Structural Representation Learning

## Question
Can PRISM learn, from chosen-action-only feedback, when a structural representation change is worth its own transformation cost?

## Method
Two arms were exposed to the controller:
- `original`: run the baseline representation directly.
- `compressed`: apply M14 lossless corridor compression, then run the same shortest-path solver.

The context used only graph size and two-neighbor corridor fraction. The controller used chosen-action-only online feedback with limited exploration. Counterfactual baseline results were computed only after decisions for evaluation.

## Result
On 90 shortest-path instances (30 instances/family, seed 42), with the final 45 held out:

- mean wall-clock delta vs direct baseline: **+0.000303 s**
- mean expansion delta: **-11 expansions**
- cost preservation: **100%**
- compressed representation selected: **20%**

## Verdict
**M15 is rejected as an end-to-end performance improvement.**

The controller learned to use compression selectively, but the saved search work still did not reliably pay for representation transformation. This reinforces a central PRISM finding: reducing algorithmic work is not enough; PRISM must optimize total execution economics.

## Research significance
M14/M15 establish a useful negative result: representation adaptation is technically feasible and lossless, but a naive or learned gate is insufficient. The next research step should investigate lower-overhead representations or a different search-space transformation rather than adding more selection machinery.
