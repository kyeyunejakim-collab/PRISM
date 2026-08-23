# PRISM — Algorithm & Defense Sheet

## 1. The one-sentence explanation

PRISM is not a replacement for A*. It is a decision framework that asks whether spending extra computation on an intervention is likely to repay its own cost, while keeping exact A* as the correctness anchor.

## 2. The algorithms you must be able to explain

### DFS — Depth First Search
DFS uses a stack. It follows one branch deeply before returning to try another branch.

- Strength: low frontier memory on many problems.
- Weakness: can spend a long time down a bad branch.
- It does not guarantee the cheapest path on weighted graphs.

### BFS — Breadth First Search
BFS uses a queue and explores by depth: all nodes one step away, then two, then three.

- Strength: finds a minimum-edge path when every edge has the same cost.
- Weakness: its frontier can become very large.
- In PRISM, BFS is eligible as an exact shortest-path baseline only for unit-cost cases.

### Dijkstra
Dijkstra always expands the lowest accumulated path cost `g(n)`.

- Strength: exact shortest paths with non-negative edge costs.
- Weakness: can explore much more of the graph than a good heuristic-guided method.
- In PRISM it is the correctness fallback when an admissible heuristic is unavailable for a shortest-path contract.

### Greedy Best-First Search
Greedy chooses using only the heuristic `h(n)`.

- Strength: often moves toward the goal quickly.
- Weakness: the path can be expensive or poor because previous cost is ignored.
- It is appropriate for experiments where a first solution may be acceptable, but it is not an exact shortest-path authority.

### A*
A* combines what has already been spent with what is estimated to remain:

`f(n) = g(n) + h(n)`

With a suitable admissible heuristic and non-negative costs, A* is the exactness anchor used by PRISM.

For the unit-cost four-direction grid, Manhattan distance is:

`h(n) = |x_goal - x| + |y_goal - y|`

It never overestimates the remaining number of moves when every move costs at least one.

## 3. M33 in plain English

M33 is a very small proposal mechanism.

1. Check whether the problem satisfies the M33 contract:
   shortest-path objective + admissible heuristic + unit-cost edges.
2. From the current node, only consider neighbours with a strictly smaller heuristic.
3. Choose the neighbour with the smallest heuristic.
4. Repeat.
5. If no strict-descent neighbour exists, **abstain immediately**.
6. If the goal is reached, the proposed path becomes an **incumbent**: a valid upper bound on the optimal cost.
7. Exact A* verifies the incumbent. M33 never gets to declare the answer correct by itself.

## 4. Why strict descent matters

Every proposal move decreases the heuristic. On a unit-cost Manhattan grid, the heuristic is an integer distance, so the proposal cannot keep wandering indefinitely without reaching the goal or getting stuck.

That makes M33 intentionally narrow. It sacrifices coverage in exchange for a cheap, easy-to-audit proposal.

## 5. Why the incumbent is useful

Suppose exact A* has a valid solution costing 46.

The incumbent tells A*:

> “There is already a solution costing 46. You only need to prove that nothing cheaper exists.”

A* can then discard frontier work whose best possible `f(n)` is already at least 46.

The key distinction is:

**incumbent = upper bound, not proof.**

The exact verifier remains responsible for optimality.

## 6. Why the 34.4% claim was retired

The original benchmark charged an O(depth) parent-chain telemetry operation to canonical A* on every expansion but did not charge an equivalent operation to the M33 comparison path.

That made the baseline artificially expensive.

The correct response was not to hide the number. The project corrected the implementation and retired the 34.4% headline.

A strong defense answer is:

> “The original result did not survive fair accounting, so I rejected the claim. The surviving contribution is the decision-value question and the conditional incumbent mechanism, not a universal speedup.”

## 7. What PRISM is actually researching

The deeper question is:

> Can a search system economically decide which computational intervention is worth purchasing?

An intervention has a price. The price includes:

- observing the problem,
- making the decision,
- running the intervention,
- verifying it,
- and continuing the remaining search.

A selector that saves search work but spends more time deciding than it saves is not economically useful.

## 8. Current selector safety rule

The selector has an explicit fallback:

**no validated profitable rule → A\***

The current calibration/evaluation deliberately did not promote a weak rule. That is a positive scientific result: the system refuses to pretend that a predictor works when the evidence is insufficient.

## 9. What the current project proves

It supports:

- a reproducible search benchmark framework;
- explicit action and cost accounting;
- exact A* as a safety/correctness anchor;
- a conditional M33 incumbent mechanism;
- controlled revalidation of the historical measurement;
- an explicit abstention mechanism;
- a selector architecture that can refuse unsupported adaptation.

## 10. What it does NOT prove

Do not claim:

- universal PRISM speedup;
- universal M33 superiority;
- a proven general profitability predictor;
- AGI;
- that M33 replaces A*;
- that the old 34.4% number is still valid.

## 11. The professor's likely questions

### “What is new about PRISM?”
The safest answer is not that PRISM invented A*. The research contribution being tested is the economic decision problem: whether a system can choose when additional computation is worth purchasing. The current work instruments that question but has not yet proved a general predictor.

### “Why not always use M33?”
Because M33 is selective. If strict descent fails, it abstains. Running it on every problem can add proposal overhead without reducing search work.

### “Why not always use A*?”
A* is the correctness anchor, but the research question asks whether a cheap intervention can sometimes provide a valuable incumbent at lower total episode cost.

### “How do you know M33 is correct?”
You do not trust M33 for correctness. Its path is treated as an incumbent and exact A* verifies it.

### “Why is Manhattan admissible here?”
On a four-direction unit-cost grid, Manhattan distance counts the minimum number of horizontal/vertical moves if obstacles were removed. Obstacles can only make the real path longer, never shorter.

### “What happens when M33 cannot find a path?”
It abstains immediately and exact A* takes over.

### “Why keep the failed 34.4% experiment?”
Because it demonstrates measurement discipline. The failure revealed an accounting asymmetry and forced the benchmark to become fairer.

### “What would you research next?”
The information bottleneck: find richer but still cheap observations that can distinguish profitable M17/M33 opportunities from A* cases without spending more computation than the opportunity is worth.

## 12. Presentation order

Use this order when demonstrating PRISM:

1. Explain A* and the exactness contract.
2. Show the M33 proposal and its strict-descent rule.
3. Click **RUN PRISM**.
4. Explain **ACTIVATE M33** versus **ABSTAIN → A***.
5. Click **STEP TRACE** and explain what the visual represents.
6. Click **RESET** and rerun with another seed/density.
7. Use the Challenge buttons to show that activation is regime-dependent.
8. Open Evidence and explicitly mention the retired 34.4% claim.
9. Finish with the economic question: *is the intelligence worth its own cost?*

## 13. The sentence to remember

> **PRISM is strongest when it knows when not to spend computation.**
