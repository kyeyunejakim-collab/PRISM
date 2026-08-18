from __future__ import annotations

from dataclasses import dataclass, field
from time import perf_counter
from typing import Callable, Hashable, Iterable, Protocol, Sequence

State = Hashable
NeighborFn = Callable[[State], Iterable[tuple[State, float]]]
HeuristicFn = Callable[[State, State], float]


@dataclass
class SearchResult:
    found: bool
    path: list[State]
    cost: float
    generated: int
    expanded: int
    peak_frontier: int
    elapsed_s: float
    max_depth: int
    metadata: dict = field(default_factory=dict)


class SearchPolicy(Protocol):
    name: str
    def search(self, start: State, goal: State, neighbors: NeighborFn, heuristic: HeuristicFn | None = None) -> SearchResult: ...


def _reconstruct(parent: dict[State, State], start: State, goal: State) -> list[State]:
    path = [goal]
    cur = goal
    while cur != start:
        cur = parent[cur]
        path.append(cur)
    path.reverse()
    return path


def _path_cost(path: Sequence[State], neighbors: NeighborFn) -> float:
    total = 0.0
    for a, b in zip(path, path[1:]):
        for nxt, w in neighbors(a):
            if nxt == b:
                total += w
                break
        else:
            raise ValueError("Path contains a non-edge")
    return total


def dfs(start: State, goal: State, neighbors: NeighborFn, heuristic: HeuristicFn | None = None) -> SearchResult:
    t0 = perf_counter(); stack = [(start, 0)]; parent = {}; seen = {start}
    generated = expanded = peak = 1; max_depth = 0
    while stack:
        node, depth = stack.pop(); expanded += 1; max_depth = max(max_depth, depth)
        if node == goal:
            return SearchResult(True, _reconstruct(parent, start, goal), _path_cost(_reconstruct(parent, start, goal), neighbors), generated, expanded, peak, perf_counter()-t0, max_depth, {"policy":"DFS"})
        children = list(neighbors(node))
        for child, _ in reversed(children):
            if child not in seen:
                seen.add(child); parent[child] = node; stack.append((child, depth+1)); generated += 1
        peak = max(peak, len(stack))
    return SearchResult(False, [], float("inf"), generated, expanded, peak, perf_counter()-t0, max_depth, {"policy":"DFS"})


def bfs(start: State, goal: State, neighbors: NeighborFn, heuristic: HeuristicFn | None = None) -> SearchResult:
    from collections import deque
    t0 = perf_counter(); q = deque([(start, 0)]); parent = {}; seen = {start}
    generated = 1; expanded = 0; peak = 1; max_depth = 0
    while q:
        node, depth = q.popleft(); expanded += 1; max_depth = max(max_depth, depth)
        if node == goal:
            path = _reconstruct(parent, start, goal)
            return SearchResult(True, path, _path_cost(path, neighbors), generated, expanded, peak, perf_counter()-t0, max_depth, {"policy":"BFS"})
        for child, _ in neighbors(node):
            if child not in seen:
                seen.add(child); parent[child] = node; q.append((child, depth+1)); generated += 1
        peak = max(peak, len(q))
    return SearchResult(False, [], float("inf"), generated, expanded, peak, perf_counter()-t0, max_depth, {"policy":"BFS"})


def astar(start: State, goal: State, neighbors: NeighborFn, heuristic: HeuristicFn | None = None) -> SearchResult:
    import heapq
    if heuristic is None: heuristic = lambda a, b: 0.0
    t0 = perf_counter(); counter = 0; heap = [(heuristic(start, goal), 0.0, counter, start, 0)]
    parent = {}; g = {start: 0.0}; generated = 1; expanded = 0; peak = 1; max_depth = 0
    while heap:
        _, cost, _, node, depth = heapq.heappop(heap)
        if cost != g.get(node): continue
        expanded += 1
        if node == goal:
            path = _reconstruct(parent, start, goal)
            return SearchResult(True, path, cost, generated, expanded, peak, perf_counter()-t0, max_depth, {"policy":"A*"})
        max_depth = max(max_depth, depth)
        for child, w in neighbors(node):
            new_g = cost + w
            if new_g < g.get(child, float("inf")):
                g[child] = new_g; parent[child] = node; counter += 1
                heapq.heappush(heap, (new_g + heuristic(child, goal), new_g, counter, child, depth + 1)); generated += 1
        peak = max(peak, len(heap))
    return SearchResult(False, [], float("inf"), generated, expanded, peak, perf_counter()-t0, max_depth, {"policy":"A*"})



# Keep Dijkstra as a distinct implementation label without duplicating the engine.
def dijkstra(start: State, goal: State, neighbors: NeighborFn, heuristic: HeuristicFn | None = None) -> SearchResult:
    r = astar(start, goal, neighbors, lambda _a, _b: 0.0)
    r.metadata = dict(r.metadata); r.metadata["policy"] = "Dijkstra"
    return r


def greedy_best_first(start: State, goal: State, neighbors: NeighborFn, heuristic: HeuristicFn | None = None) -> SearchResult:
    import heapq
    if heuristic is None: heuristic = lambda a, b: 0.0
    t0 = perf_counter(); counter = 0; heap = [(heuristic(start, goal), counter, start)]
    parent = {}; seen = {start}; generated = 1; expanded = 0; peak = 1; max_depth = 0
    while heap:
        _, _, node = heapq.heappop(heap); expanded += 1
        depth = 0; p = node
        while p != start:
            depth += 1; p = parent[p]
        max_depth = max(max_depth, depth)
        if node == goal:
            path = _reconstruct(parent, start, goal)
            return SearchResult(True, path, _path_cost(path, neighbors), generated, expanded, peak, perf_counter()-t0, max_depth, {"policy":"Greedy"})
        for child, _ in neighbors(node):
            if child not in seen:
                seen.add(child); parent[child] = node; counter += 1
                heapq.heappush(heap, (heuristic(child, goal), counter, child)); generated += 1
        peak = max(peak, len(heap))
    return SearchResult(False, [], float("inf"), generated, expanded, peak, perf_counter()-t0, max_depth, {"policy":"Greedy"})


def pilot_search(policy: str, start: State, goal: State, neighbors: NeighborFn, heuristic: HeuristicFn | None = None, expansion_budget: int = 32) -> dict:
    """Run only a bounded prefix of a policy for online progress measurement.

    This intentionally returns *partial* telemetry and never returns a solution
    unless the goal happens to be reached inside the pilot. It is used by the
    M4 research controller to test whether early progress is predictive enough
    to justify a policy commitment.
    """
    import heapq
    from collections import deque
    budget=max(1,expansion_budget); generated=1; expanded=0; frontier=1; found=False; max_depth=0
    if policy=="DFS":
        frontier_obj=[(start,0)]; seen={start}
        while frontier_obj and expanded<budget:
            node,depth=frontier_obj.pop(); expanded+=1; max_depth=max(max_depth,depth)
            if node==goal: found=True; break
            for child,_ in reversed(list(neighbors(node))):
                if child not in seen: seen.add(child); frontier_obj.append((child,depth+1)); generated+=1
            frontier=max(frontier,len(frontier_obj))
    elif policy=="BFS":
        q=deque([(start,0)]); seen={start}
        while q and expanded<budget:
            node,depth=q.popleft(); expanded+=1; max_depth=max(max_depth,depth)
            if node==goal: found=True; break
            for child,_ in neighbors(node):
                if child not in seen: seen.add(child); q.append((child,depth+1)); generated+=1
            frontier=max(frontier,len(q))
    else:
        h=(heuristic or (lambda _a,_b:0.0)) if policy!="Dijkstra" else (lambda _a,_b:0.0)
        heap=[(h(start,goal) if policy in {"A*","Greedy"} else 0.0,0,start,0.0,0)]; seen_cost={start:0.0}; counter=0
        while heap and expanded<budget:
            score,_,node,cost,depth=heapq.heappop(heap)
            if policy in {"A*","Dijkstra"} and cost!=seen_cost.get(node): continue
            expanded+=1; max_depth=max(max_depth,depth)
            if node==goal: found=True; break
            for child,w in neighbors(node):
                nc=cost+w
                if policy=="Greedy":
                    if child in seen_cost: continue
                    seen_cost[child]=nc; counter+=1; heapq.heappush(heap,(h(child,goal),counter,child,nc,depth+1)); generated+=1
                elif nc<seen_cost.get(child,float("inf")):
                    seen_cost[child]=nc; counter+=1; heapq.heappush(heap,(nc+(h(child,goal) if policy=="A*" else 0.0),counter,child,nc,depth+1)); generated+=1
            frontier=max(frontier,len(heap))
    return {"policy":policy,"expanded":expanded,"generated":generated,"peak_frontier":frontier,"found":found,"progress":generated/max(expanded,1),"max_depth":max_depth}
