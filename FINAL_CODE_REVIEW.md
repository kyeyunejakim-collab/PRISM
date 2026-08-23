# PRISM Final Code + Presentation Review

## Review outcome

The packaged PRISM source was inspected at the Python algorithm layer and the frontend/deployment layer.

### Automated validation

- Python test suite: **28/28 passed**
- Python source compilation: **passed**
- Frontend JavaScript syntax check: **passed**
- Cloudflare Worker JavaScript syntax check: **passed**
- Hosted API logic smoke test: **passed**
- Local Python API smoke test: **passed**

## Important issues found and corrected

### 1. Hosted button/API mismatch

The frontend called `/api/run`, but the original hosted deployment path only supplied static frontend files. The API existed in `scripts/server.py`, which is a local Python server and is not automatically available on Cloudflare.

**Correction:** added `worker.js` + `wrangler.jsonc`. The Worker serves the frontend assets and handles `/api/run`.

### 2. Missing Reset control

The presentation had Run and Step controls but no Reset action.

**Correction:** added a real Reset button that clears the trace, metrics, state, density and seed.

### 3. Weak frontend error handling

The original frontend assumed every `/api/run` response was JSON success.

**Correction:** the frontend now checks HTTP status, validates the seed, reports API failures visibly, and prevents a failed request from leaving the UI in a disabled state.

### 4. Trace coordinate bug in the Python demo

The grid assigns node IDs only to open cells. Therefore `node_id % 24` and `node_id // 24` are not reliable `(x,y)` coordinates when obstacles exist.

**Correction:** `GraphInstance` now retains an explicit node-to-coordinate map and the local API uses it.

### 5. Exact verifier edge case

The earlier incumbent verifier could return `found=True` with an empty path when an incumbent caused the frontier to be pruned before the goal was popped. It also treated an unsolved no-incumbent search as a successful result.

**Correction:** the exact verifier now accepts the valid incumbent path when available and returns correct `found=False` semantics when no solution exists.

### 6. Proposal/verifier path propagation

M17, M19, M20 and M33 now pass their actual proposal path to the exact verifier when they have one. The proposal remains untrusted; it is only an upper bound.

## Algorithmic interpretation

The conventional search algorithms remain conventional:

- DFS: depth-first stack search.
- BFS: breadth-first queue search for unit-cost minimum-edge paths.
- Dijkstra: lowest accumulated-cost search.
- Greedy: heuristic-only goal-directed search.
- A*: `f=g+h`, used as the exactness anchor.
- M33: strict heuristic descent → incumbent → exact A* verification.

The project does **not** claim that these algorithms were invented by PRISM.

## Scientific boundary

The original 34.4% M33 speedup is still retired.

The code review did not alter that conclusion. The surviving claim is narrower: M33 can sometimes produce a useful incumbent under a strict eligibility contract, while exact A* preserves correctness.

The hosted Worker is a demonstration port. The Python engine and stored benchmark results remain the research source of truth.

## Deployment

From the repository root:

```powershell
npx.cmd wrangler@latest login
npx.cmd wrangler@latest deploy
```

The configured Worker name is `prism`, matching the existing `prism.kyeyunejakim.workers.dev` service.

## Presentation controls verified

- Run PRISM
- Step Trace
- Reset
- Professor Mode
- Low Obstacles
- High Obstacles
- Cluttered Field
- Dense Field
- RUN / RESEARCH / EVIDENCE / CHALLENGE / ARCHITECTURE navigation
