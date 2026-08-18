
from __future__ import annotations
import heapq
from time import perf_counter
import numpy as np
from .benchmark import GraphInstance
from .core import SearchResult, _reconstruct
from .m23 import TieModel, node_features

def compile_goal_field(inst:GraphInstance, model:TieModel):
    scores=np.empty(max(inst.adjacency)+1,float)
    for n in inst.adjacency:
        scores[n]=float(((node_features(inst,n,0.,0)-model.mean)/model.scale)@model.coef)
    return scores, float(model.coef[2]/model.scale[2])

def astar_field(inst:GraphInstance, field):
    scores,gcoef=field
    t0=perf_counter(); heap=[]; counter=0; g={inst.start:0.}; parent={}; depth={inst.start:0}
    heapq.heappush(heap,(inst.h(inst.start,inst.goal),-scores[inst.start],counter,inst.start))
    generated=1; expanded=0; peak=1
    while heap:
        f,_,_,n=heapq.heappop(heap); cost=g[n]
        if f!=cost+inst.h(n,inst.goal): continue
        expanded+=1
        if n==inst.goal:
            return SearchResult(True,_reconstruct(parent,inst.start,inst.goal),cost,generated,expanded,peak,perf_counter()-t0,depth[n],{"policy":"PRISM-M25"})
        for v,w in inst.neighbors(n):
            ng=cost+w
            if ng<g.get(v,float("inf")):
                g[v]=ng; parent[v]=n; depth[v]=depth[n]+1; counter+=1
                heapq.heappush(heap,(ng+inst.h(v,inst.goal),-(scores[v]+gcoef*ng),counter,v)); generated+=1
        peak=max(peak,len(heap))
    return SearchResult(False,[],float("inf"),generated,expanded,peak,perf_counter()-t0,0,{"policy":"PRISM-M25"})
