from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Iterable

from .core import State

@dataclass(frozen=True)
class GraphInstance:
    name: str
    adjacency: dict[int, tuple[tuple[int, float], ...]]
    start: int
    goal: int
    heuristic: dict[int, float]
    objective: str = "shortest_path"
    heuristic_admissible: bool = True
    unit_cost: bool = True
    domain: str = "grid"
    coordinates: dict[int, tuple[int, int]] | None = None

    def neighbors(self, node: int) -> Iterable[tuple[int, float]]:
        return self.adjacency.get(node, ())
    def h(self, node: int, goal: int) -> float:
        return self.heuristic[node]


def _grid(width: int, height: int, wall_probability: float, seed: int, weight_mode: str = "unit", heuristic_mode: str = "manhattan") -> GraphInstance:
    rng = random.Random(seed)
    cells = [(x, y) for y in range(height) for x in range(width)]
    blocked = {c for c in cells if rng.random() < wall_probability}
    start_xy, goal_xy = (0, 0), (width-1, height-1)
    blocked.discard(start_xy); blocked.discard(goal_xy)
    x, y = start_xy; corridor = {start_xy, goal_xy}
    while (x, y) != goal_xy:
        if x < width-1 and (y == height-1 or rng.random() < 0.6): x += 1
        else: y += 1
        corridor.add((x, y))
    blocked -= corridor
    open_cells = [c for c in cells if c not in blocked]
    ids = {c:i for i,c in enumerate(open_cells)}
    adj = {ids[c]:[] for c in open_cells}
    for x,y in open_cells:
        a=ids[(x,y)]
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            n=(x+dx,y+dy)
            if n in ids:
                if weight_mode == "unit": w=1.0
                elif weight_mode == "heterogeneous": w=float(rng.choice([1,1,1,2,3,5,8]))
                else: w=float(rng.randint(1,10))
                adj[a].append((ids[n],w))
    goal_id, start_id = ids[goal_xy], ids[start_xy]
    if heuristic_mode == "manhattan":
        # Admissible whenever every edge weight >= 1.
        h={ids[(x,y)]:abs(x-goal_xy[0])+abs(y-goal_xy[1]) for x,y in open_cells}
        admissible=True
    elif heuristic_mode == "zero":
        h={i:0.0 for i in adj}; admissible=True
    else:
        h={ids[(x,y)]:float(2*(abs(x-goal_xy[0])+abs(y-goal_xy[1]))) for x,y in open_cells}
        admissible=False
    return GraphInstance(
        f"grid_{width}x{height}_p{wall_probability:.2f}_{weight_mode}_{heuristic_mode}_s{seed}",
        {k:tuple(v) for k,v in adj.items()},
        start_id, goal_id, h, "shortest_path", admissible, weight_mode=="unit", "grid",
        {i: c for c, i in ids.items()}
    )


def grid_instance(width:int,height:int,wall_probability:float,seed:int)->GraphInstance:
    return _grid(width,height,wall_probability,seed,"unit","manhattan")


def heterogeneous_suite(instances_per_family:int=12, seed:int=42)->list[GraphInstance]:
    out=[]
    families=[
        ("shortest_unit_informed", lambda s:_grid(24,24,0.20,s,"unit","manhattan")),
        ("shortest_weighted_informed", lambda s:_grid(24,24,0.20,s,"heterogeneous","manhattan")),
        ("shortest_weighted_zero", lambda s:_grid(24,24,0.20,s,"heterogeneous","zero")),
    ]
    for fi,(name,make) in enumerate(families):
        for i in range(instances_per_family):
            out.append(make(seed+fi*1000+i))
    # First-solution regimes deliberately relax the optimality contract. These
    # exist to test whether PRISM can recognize when fast satisficing search is
    # legitimate rather than incorrectly applying shortest-path assumptions.
    for i in range(instances_per_family):
        inst=_grid(24,24,0.20,seed+4000+i,"unit","manhattan")
        out.append(GraphInstance(inst.name.replace("shortest", "first"), inst.adjacency, inst.start, inst.goal, inst.heuristic, "first_solution", False, inst.unit_cost, "grid", inst.coordinates))
    for i in range(instances_per_family):
        inst=_grid(24,24,0.20,seed+5000+i,"unit","zero")
        out.append(GraphInstance(inst.name.replace("shortest", "first"), inst.adjacency, inst.start, inst.goal, inst.heuristic, "first_solution", False, inst.unit_cost, "grid", inst.coordinates))
    return out


def suite(instances_per_tier:int=10, seed:int=42)->list[GraphInstance]:
    tiers=[(10,10,0.05),(12,12,0.15),(16,16,0.22),(20,20,0.30)]
    out=[]
    for tier_idx,(w,h,p) in enumerate(tiers):
        for i in range(instances_per_tier): out.append(grid_instance(w,h,p,seed+tier_idx*1000+i))
    return out
