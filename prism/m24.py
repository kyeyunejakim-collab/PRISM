
from __future__ import annotations
import heapq
from time import perf_counter
from dataclasses import dataclass
import numpy as np
from .benchmark import GraphInstance
from .core import SearchResult, _reconstruct
from .m23 import TieModel, node_features, fit_path_affinity

@dataclass
class StaticScoreField:
    scores: np.ndarray
    g_coef: float

def compile_score_field(inst:GraphInstance, model:TieModel)->StaticScoreField:
    # Precompute all node-local features once. Dynamic g/depth effects are
    # intentionally separated; only the learned g coefficient is applied at runtime.
    coef=model.coef
    base=[]
    for n in inst.adjacency:
        x=node_features(inst,n,0.0,0)
        base.append(float(((x-model.mean)/model.scale)@coef))
    return StaticScoreField(np.asarray(base), float(coef[2]/model.scale[2]))

def astar_compiled(inst, field:StaticScoreField):
    t0=perf_counter(); heap=[]; counter=0
    g={inst.start:0.}; parent={}; depth={inst.start:0}
    sec=-field.scores[inst.start]
    heapq.heappush(heap,(inst.h(inst.start,inst.goal),sec,counter,inst.start))
    generated=1; expanded=0; peak=1
    while heap:
        f,_,_,node=heapq.heappop(heap); cost=g[node]
        if f != cost+inst.h(node,inst.goal): continue
        expanded+=1
        if node==inst.goal:
            return SearchResult(True,_reconstruct(parent,inst.start,inst.goal),cost,generated,expanded,peak,perf_counter()-t0,depth[node],{"policy":"PRISM-M24"})
        for child,w in inst.neighbors(node):
            ng=cost+w
            if ng<g.get(child,float("inf")):
                g[child]=ng; parent[child]=node; depth[child]=depth[node]+1; counter+=1
                # Keep exact A* primary key; learned field is secondary only.
                sec=-(field.scores[child] + field.g_coef*ng)
                heapq.heappush(heap,(ng+inst.h(child,inst.goal),sec,counter,child)); generated+=1
        peak=max(peak,len(heap))
    return SearchResult(False,[],float("inf"),generated,expanded,peak,perf_counter()-t0,0,{"policy":"PRISM-M24"})
