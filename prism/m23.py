
from __future__ import annotations
import heapq
from dataclasses import dataclass
from time import perf_counter
import numpy as np
from .benchmark import GraphInstance
from .core import SearchResult, _reconstruct

def node_features(inst,node,g=0.0,depth=0):
    ns=list(inst.neighbors(node)); hs=[inst.h(v,inst.goal) for v,_ in ns]
    h=inst.h(node,inst.goal); deg=len(ns)
    if hs:
        mean=sum(hs)/len(hs); var=sum((x-mean)**2 for x in hs)/len(hs)
        improv=sum(x<h for x in hs)/len(hs)
    else: mean=h; var=0.; improv=0.
    return np.array([1.,h,g,deg,mean,var,improv,g/(h+1.),depth],float)

@dataclass
class TieModel:
    mean:np.ndarray; scale:np.ndarray; coef:np.ndarray
    def score(self,x):
        return float(((x-self.mean)/self.scale)@self.coef)

def fit_path_affinity(instances,ridge=8.0):
    """Offline model: learn which nodes tend to belong to an optimal path.

    Deployment remains exact because the learned score is ONLY a secondary
    key after admissible A* f=g+h. The model cannot change the returned cost.
    """
    X=[]; y=[]
    for inst in instances:
        # Run exact A* once for training labels.
        t0=perf_counter()
        heap=[(inst.h(inst.start,inst.goal),0,inst.start)]
        g={inst.start:0.}; parent={}; depth={inst.start:0}; seen_order=[]
        counter=0
        while heap:
            f,_,n=heapq.heappop(heap)
            if f != g[n]+inst.h(n,inst.goal): continue
            seen_order.append(n)
            if n==inst.goal: break
            for v,w in inst.neighbors(n):
                ng=g[n]+w
                if ng<g.get(v,float("inf")):
                    g[v]=ng; parent[v]=n; depth[v]=depth[n]+1; counter+=1
                    heapq.heappush(heap,(ng+inst.h(v,inst.goal),counter,v))
        if inst.goal not in parent and inst.goal!=inst.start: continue
        path=set(_reconstruct(parent,inst.start,inst.goal))
        # Sample all expanded nodes; cap to keep training cheap.
        for n in seen_order[:1500]:
            X.append(node_features(inst,n,g.get(n,0.),depth.get(n,0)))
            y.append(1.0 if n in path else 0.0)
    X=np.vstack(X); y=np.asarray(y)
    mean=X.mean(0); scale=X.std(0); scale[scale<1e-9]=1.
    Z=(X-mean)/scale
    # Ridge regression as a tiny, deterministic proxy for path affinity.
    coef=np.linalg.solve(Z.T@Z+ridge*np.eye(Z.shape[1]),Z.T@y)
    return TieModel(mean,scale,coef)

def astar_path_affinity(inst,model):
    t0=perf_counter(); heap=[]; counter=0
    g={inst.start:0.}; parent={}; depth={inst.start:0}
    x=node_features(inst,inst.start,0.,0); sec=-model.score(x)
    heapq.heappush(heap,(inst.h(inst.start,inst.goal),sec,counter,inst.start))
    generated=1; expanded=0; peak=1
    while heap:
        f,_,_,node=heapq.heappop(heap)
        cost=g[node]
        if f != cost+inst.h(node,inst.goal): continue
        expanded+=1
        if node==inst.goal:
            return SearchResult(True,_reconstruct(parent,inst.start,inst.goal),cost,generated,expanded,peak,perf_counter()-t0,depth[node],{"policy":"PRISM-M23"})
        for child,w in inst.neighbors(node):
            ng=cost+w
            if ng<g.get(child,float("inf")):
                g[child]=ng; parent[child]=node; depth[child]=depth[node]+1; counter+=1
                sec=-model.score(node_features(inst,child,ng,depth[child]))
                heapq.heappush(heap,(ng+inst.h(child,inst.goal),sec,counter,child)); generated+=1
        peak=max(peak,len(heap))
    return SearchResult(False,[],float("inf"),generated,expanded,peak,perf_counter()-t0,0,{"policy":"PRISM-M23"})
