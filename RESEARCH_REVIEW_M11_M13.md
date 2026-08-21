# PRISM APEX — M11–M13 Research Review

## Why these experiments were challenged

The project has reached the point where "adaptive" alone is not a contribution. Algorithm selection, adaptive operator selection, and computation selection are established research areas. Recent literature includes work on information-directed selection, adaptive operator selection, and learning to select computations. PRISM therefore treats these mechanisms as prior art to beat or build on, not as novelty by label.

## M11 — Empirical VOI

Question: Can a learned empirical estimate of the value of metareasoning decide when PRISM should think?

Result: No defensible win. The gate invoked full reasoning on the entire held-out set; mean regret was 99.84 expansions and mean elapsed time 0.000859s. The oracle-best mean time was 0.000329s.

Interpretation: sparse counterfactual experience did not provide a sufficiently calibrated VOI signal.

## M12 — Progress Racing

Question: Can bounded online racing discover the best first-solution policy before spending too much work?

Result: No. Mean regret was 595.05 expansions; zero-regret rate was 0%; mean elapsed time was 0.000468s versus 0.000137s for the oracle-best policy.

Interpretation: restart/pilot overhead dominated and the progress signal was not predictive enough.

## M13 — Hard-Budget Metareasoning

Question: Does explicitly capping meta-computation make adaptive reasoning self-financing?

Result: Not yet. Mean regret was 109.35 expansions and zero-regret rate was 0% on the tested first-solution set.

Interpretation: a hard budget prevents runaway overhead but does not solve the information problem.

## Research pivot

Do not add more selection heuristics merely because the controller is weak. The next phase should seek a capability where adaptation changes the search process itself, not merely the choice of an existing algorithm. Candidate investigations include learned ordering/branch prioritization, duplicate-state prediction, frontier compaction, problem-specific transposition structures, and hardware-aware representations. Each candidate must first survive a prior-art review and a falsifiable benchmark.

## Integrity rule

All negative results remain in the project. Oracle evaluations are post-hoc and are never supplied to the decision mechanism during held-out evaluation.
