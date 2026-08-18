from __future__ import annotations
import heapq
from dataclasses import dataclass
from time import perf_counter
import numpy as np
from .benchmark import GraphInstance
from .core import SearchResult, _reconstruct

@dataclass(frozen=True)
class GraphField:
    node_ids: tuple[int, ...]
    features: np.ndarray
    degree: np.ndarray
    avg_degree_neighbor: np.ndarray
    local_variance: np.ndarray


def build_graph_field(inst: GraphInstance) -> GraphField:
    """Goal-independent structural field; computed once and reusable across goals."""
    t0 = perf_counter()
    ids = tuple(sorted(inst.adjacency))
    idx = {n:i for i,n in enumerate(ids)}
    deg = np.array([len(inst.adjacency[n]) for n in ids], dtype=float)
    avg_n = np.zeros(len(ids), dtype=float)
    var = np.zeros(len(ids), dtype=float)
    for i,n in enumerate(ids):
        ns = [v for v,_ in inst.adjacency[n]]
        vals = [deg[idx[v]] for v in ns]
        if vals:
            avg_n[i] = float(np.mean(vals)); var[i] = float(np.var(vals))
    features = np.column_stack([np.ones(len(ids)), deg, avg_n, var])
    return GraphField(ids, features, deg, avg_n, var)


def compile_goal_scores(inst: GraphInstance, field: GraphField) -> np.ndarray:
    """Cheap goal-specific score using reusable graph features + current heuristic."""
    # Structural terms are deliberately secondary only. Lower local branching and
    # lower neighborhood variance get a slight preference; h remains primary in A*.
    h = np.array([inst.h(n, inst.goal) for n in field.node_ids], dtype=float)
    d = field.degree; av = field.avg_degree_neighbor; va = field.local_variance
    z = lambda x: (x - x.mean()) / (x.std() + 1e-9)
    return -(0.20*z(h) + 0.10*z(d) + 0.05*z(av) + 0.03*z(va))


def astar_graph_field(inst: GraphInstance, field: GraphField) -> SearchResult:
    t0 = perf_counter(); scores = compile_goal_scores(inst, field)
    score = {n: float(scores[i]) for i,n in enumerate(field.node_ids)}
    heap=[]; counter=0; g={inst.start:0.}; parent={}; depth={inst.start:0}
    heapq.heappush(heap,(inst.h(inst.start,inst.goal),-score[inst.start],counter,inst.start))
    generated=1; expanded=0; peak=1
    while heap:
        f,_,_,n=heapq.heappop(heap); cost=g[n]
        if f != cost+inst.h(n,inst.goal): continue
        expanded += 1
        if n==inst.goal:
            return SearchResult(True,_reconstruct(parent,inst.start,inst.goal),cost,generated,expanded,peak,perf_counter()-t0,depth[n],{"policy":"PRISM-M26"})
        for v,w in inst.neighbors(n):
            ng=cost+w
            if ng<g.get(v,float('inf')):
                g[v]=ng; parent[v]=n; depth[v]=depth[n]+1; counter+=1
                heapq.heappush(heap,(ng+inst.h(v,inst.goal),-score[v],counter,v)); generated+=1
        peak=max(peak,len(heap))
    return SearchResult(False,[],float('inf'),generated,expanded,peak,perf_counter()-t0,0,{"policy":"PRISM-M26"})


def batch_goal_queries(inst: GraphInstance, goals: list[int], field: GraphField) -> dict:
    """Evaluate reusable field over many goal queries, reporting compilation amortization."""
    t0=perf_counter(); rows=[]
    for goal in goals:
        q=GraphInstance(inst.name,inst.adjacency,inst.start,goal,inst.heuristic,inst.objective,inst.heuristic_admissible,inst.unit_cost,inst.domain)
        r=astar_graph_field(q,field); rows.append(r)
    return {"queries":len(rows),"total_time":perf_counter()-t0,"rows":rows}
