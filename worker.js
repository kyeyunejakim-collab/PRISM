/**
 * PRISM hosted demonstration endpoint.
 *
 * This is the Cloudflare Pages equivalent of scripts/server.py:
 * - deterministic 24x24 unit-cost Manhattan grid
 * - M33 strict-descent proposal with immediate abstention
 * - exact A* verification with an incumbent
 * - trace coordinates are real grid coordinates, not node-id arithmetic
 *
 * It is a presentation endpoint, not a substitute for the Python research
 * engine or the stored benchmark evidence.
 */

function rng(seed) {
  let a = (seed >>> 0) || 1;
  return () => {
    a += 0x6D2B79F5;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function buildGrid(width, height, wallProbability, seed) {
  const random = rng(seed);
  const cells = [];
  const blocked = new Set();

  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      cells.push([x, y]);
      if (random() < wallProbability) blocked.add(`${x},${y}`);
    }
  }

  const start = [0, 0];
  const goal = [width - 1, height - 1];
  blocked.delete("0,0");
  blocked.delete(`${goal[0]},${goal[1]}`);

  // Preserve the same guaranteed-corridor idea as the Python benchmark.
  let x = 0, y = 0;
  blocked.delete("0,0");
  while (x !== goal[0] || y !== goal[1]) {
    if (x < goal[0] && (y === goal[1] || random() < 0.6)) x++;
    else y++;
    blocked.delete(`${x},${y}`);
  }

  const idByKey = new Map();
  const pointById = [];
  for (const [cx, cy] of cells) {
    if (!blocked.has(`${cx},${cy}`)) {
      const id = pointById.length;
      idByKey.set(`${cx},${cy}`, id);
      pointById.push([cx, cy]);
    }
  }

  const adjacency = Array.from({ length: pointById.length }, () => []);
  const dirs = [[1,0],[-1,0],[0,1],[0,-1]];
  for (let id = 0; id < pointById.length; id++) {
    const [cx, cy] = pointById[id];
    for (const [dx, dy] of dirs) {
      const key = `${cx + dx},${cy + dy}`;
      if (idByKey.has(key)) adjacency[id].push([idByKey.get(key), 1]);
    }
  }

  const startId = idByKey.get("0,0");
  const goalId = idByKey.get(`${goal[0]},${goal[1]}`);

  return { width, height, adjacency, pointById, startId, goalId, h: (id) => {
    const [px, py] = pointById[id];
    return Math.abs(px - goal[0]) + Math.abs(py - goal[1]);
  }};
}

function astar(grid, incumbent = Number.POSITIVE_INFINITY, traceLimit = 320) {
  const started = performance.now();
  const heap = [];
  let sequence = 0;
  const g = new Map([[grid.startId, 0]]);
  const parent = new Map();
  const trace = [];
  const closed = new Set();
  let generated = 1;
  let expanded = 0;
  let pruned = 0;

  const push = (item) => {
    heap.push(item);
    let i = heap.length - 1;
    while (i > 0) {
      const p = (i - 1) >> 1;
      if (heap[p][0] <= item[0]) break;
      heap[i] = heap[p];
      i = p;
    }
    heap[i] = item;
  };
  const pop = () => {
    const root = heap[0];
    const last = heap.pop();
    if (heap.length) {
      let i = 0;
      while (true) {
        let c = i * 2 + 1;
        if (c >= heap.length) break;
        if (c + 1 < heap.length && heap[c + 1][0] < heap[c][0]) c++;
        if (heap[c][0] >= last[0]) break;
        heap[i] = heap[c];
        i = c;
      }
      heap[i] = last;
    }
    return root;
  };

  push([grid.h(grid.startId), 0, sequence++, grid.startId]);
  let best = incumbent;

  while (heap.length) {
    const [f, cost, , u] = pop();
    if (cost !== g.get(u)) continue;
    if (f >= best) { pruned++; continue; }

    expanded++;
    if (trace.length < traceLimit) {
      trace.push({ x: grid.pointById[u][0], y: grid.pointById[u][1], state: "expanded",
        neighbors: grid.adjacency[u].map(([v]) => grid.pointById[v]) });
    }

    if (u === grid.goalId) {
      best = cost;
      break;
    }

    for (const [v, w] of grid.adjacency[u]) {
      const next = cost + w;
      if (next >= best) { pruned++; continue; }
      if (next < (g.get(v) ?? Number.POSITIVE_INFINITY)) {
        g.set(v, next);
        parent.set(v, u);
        generated++;
        push([next + grid.h(v), next, sequence++, v]);
      }
    }
  }

  const path = [];
  if (g.has(grid.goalId) && g.get(grid.goalId) <= best) {
    let cur = grid.goalId;
    path.push(grid.pointById[cur]);
    while (cur !== grid.startId) {
      cur = parent.get(cur);
      if (cur === undefined) break;
      path.push(grid.pointById[cur]);
    }
    path.reverse();
  }

  return {
    found: path.length > 0,
    cost: best,
    generated,
    expanded,
    pruned,
    elapsed_ms: performance.now() - started,
    trace,
    path
  };
}

function m33(grid) {
  const started = performance.now();
  let current = grid.startId;
  let currentH = grid.h(current);
  let cost = 0;
  const seen = new Set([current]);
  const proposalPath = [current];

  while (current !== grid.goalId) {
    const choices = [];
    for (const [v] of grid.adjacency[current]) {
      if (seen.has(v)) continue;
      const hv = grid.h(v);
      if (hv < currentH) choices.push([hv, v]);
    }

    if (!choices.length) {
      const proposalMs = performance.now() - started;
      const exact = astar(grid);
      return {
        ...exact,
        activated: false,
        proposal_time_ms: proposalMs,
        proposal_steps: proposalPath.length - 1,
        abstain_reason: "no-strict-descent",
        elapsed_ms: proposalMs + exact.elapsed_ms,
        trace: exact.trace
      };
    }

    choices.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    currentH = choices[0][0];
    current = choices[0][1];
    seen.add(current);
    proposalPath.push(current);
    cost += 1;
  }

  const proposalMs = performance.now() - started;
  const exact = astar(grid, cost);
  const proposalTrace = proposalPath.map((id) => ({
    x: grid.pointById[id][0],
    y: grid.pointById[id][1],
    state: "path",
    neighbors: grid.adjacency[id].map(([v]) => grid.pointById[v])
  }));

  return {
    ...exact,
    activated: true,
    proposal_time_ms: proposalMs,
    proposal_steps: proposalPath.length - 1,
    abstain_reason: "reached-goal",
    elapsed_ms: proposalMs + exact.elapsed_ms,
    trace: proposalTrace
  };
}

async function onRequestGet(context) {
  const url = new URL(context.request.url);
  const p = Number(url.searchParams.get("p") ?? "0.02");
  const seed = Number.parseInt(url.searchParams.get("seed") ?? "42", 10);

  if (!Number.isFinite(p) || p < 0 || p > 0.9) {
    return Response.json({ error: "Obstacle density must be between 0 and 0.9." }, { status: 400 });
  }
  if (!Number.isInteger(seed) || seed < 0) {
    return Response.json({ error: "Seed must be a non-negative integer." }, { status: 400 });
  }

  const grid = buildGrid(24, 24, p, seed);
  const started = performance.now();
  const result = m33(grid);
  const totalMs = performance.now() - started;

  // Compare against the same exact A* implementation on the same frozen graph.
  const fair = astar(grid);
  const regretPct = fair.elapsed_ms > 0 ? ((result.elapsed_ms / fair.elapsed_ms) - 1) * 100 : 0;

  return Response.json({
    decision: result.activated ? "ACTIVATE M33" : "ABSTAIN → A*",
    activated: result.activated,
    runtime_ms: totalMs,
    expanded: result.expanded,
    cost: result.cost,
    regret_pct: regretPct,
    reason: result.activated
      ? "Strict heuristic descent reached the goal; exact A* verification preserved the incumbent."
      : "No complete strict-descent proposal; exact A* retained the shortest-path contract.",
    width: grid.width,
    height: grid.height,
    trace: result.trace,
    path: result.path,
    proposal_steps: result.proposal_steps,
    proposal_time_ms: result.proposal_time_ms
  }, { headers: { "Cache-Control": "no-store" } });
}


export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === "/api/run" && request.method === "GET") {
      return onRequestGet({ request });
    }
    if (request.method !== "GET" && request.method !== "HEAD") {
      return new Response("Method Not Allowed", { status: 405 });
    }
    return env.ASSETS.fetch(request);
  }
};
