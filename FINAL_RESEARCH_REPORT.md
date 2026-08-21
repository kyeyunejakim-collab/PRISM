# PRISM — Final Research Report for Current Implementation Cycle

## 1. Research origin

PRISM (Problem-space Reasoning & Intelligent Search Methodology) began as an
investigation into search strategy selection and evolved toward a narrower
question: whether extra computational intelligence is worth its own cost.

## 2. M33 and the measurement correction

M33 survived as a small strict-descent incumbent proposal around exact A*. It
can provide a strong incumbent in favorable unit-cost Manhattan-grid geometry,
while exact A* remains responsible for correctness.

The historical 34.4% speedup claim is permanently retired. The original
comparison charged an extra measurement path to the baseline but not to the
compared mechanism. The corrected work therefore treats the old result as a
lesson about experimental design, not as current evidence.

## 3. Decision-value evidence

The stored Decision-Value Validation Report evaluated 120 frozen instances
with A*, M17+A* and M33+A*. Under its conservative oracle, A* was the robust
winner on 105 instances, M33 on 12 and M17 on 3. The report also recorded five
M33 missed opportunities and concluded that feature-acquisition cost had not
yet been directly benchmarked. The report explicitly states that a reliable
pre-intervention policy had not been demonstrated.

## 4. Implementation response

The current package implements the next research layer as a transparent
cost-aware selector instrument rather than pretending that a learned policy
already exists.

The selector observes a bounded structural probe, charges observation and
decision time, and may select only among A*, M17 and M33. Unmatched or
unvalidated cases fall back to exact A*.

## 5. New calibration/evaluation

A fresh calibration workload of 120 instances was generated using disjoint
seeds from the evaluation workload. The calibration process considered paired
A*, M17 and M33 runtimes and promoted only repeated, conservative intervention
patterns.

No rule passed the promotion gate.

A fresh 120-instance evaluation therefore exercised the selector with an empty
promoted-rule set. The selector chose A* for all 120 cases. The independent
oracle nevertheless found heterogeneous action value: A* 58, M17 23 and M33
39 cases.

This is evidence that the action-value problem remains real, while the current
cheap feature representation is insufficient to exploit it safely.

## 6. What this proves

- The selector architecture can charge observation and decision work.
- The action space can be represented explicitly.
- A* can remain the correctness-preserving safety action.
- The implementation can refuse to promote a policy when evidence is weak.
- The independent workload still contains heterogeneous action value.

## 7. What this does not prove

- It does not prove PRISM is faster than A*.
- It does not prove that the current selector predicts profitable interventions.
- It does not prove general novelty.
- It does not justify ML, reinforcement learning, GPU acceleration or another
  large mechanism.
- It does not resurrect the 34.4% claim.

## 8. Final interpretation

The strongest current scientific position is not that PRISM has solved adaptive
search. It is that PRISM has turned the broad idea into a falsifiable economic
question and has built the instrumentation needed to refuse unsupported
adaptation.

The next useful experiment should attack the information bottleneck: determine
whether richer but still cheap observations can distinguish the 23 M17 and 39
M33 oracle opportunities from the 58 A* opportunities without making the
observation process more expensive than the opportunity it is trying to find.

Only evidence from that experiment should authorize a more sophisticated
selector.
