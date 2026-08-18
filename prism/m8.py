from __future__ import annotations
from dataclasses import dataclass
from math import sqrt
from time import perf_counter

@dataclass
class FastExperience:
    signature: tuple[float,...]
    policy: str
    work: float

class FastPathMemory:
    """Low-cost experience index used to test amortized meta-reasoning.

    The signature deliberately uses only information available without a graph
    probe: objective flags, cost/heuristic flags, start degree and local goal
    distance. It is not allowed to see benchmark oracle outcomes.
    """
    def __init__(self,k=5): self.k=max(1,k); self.rows=[]
    def signature(self,instance):
        deg=len(tuple(instance.neighbors(instance.start)))
        return (float(instance.objective=="shortest_path"),float(instance.unit_cost),float(instance.heuristic_admissible),float(deg),float(instance.h(instance.start,instance.goal)))
    def add(self,sig,policy,work): self.rows.append(FastExperience(tuple(sig),policy,float(work)))
    def predict(self,sig,policies):
        q=tuple(sig); out={p:[] for p in policies}
        for r in self.rows:
            if r.policy in out:
                d=sqrt(sum((a-b)**2 for a,b in zip(q,r.signature)))
                out[r.policy].append((d,r.work))
        pred={}
        for p,rows in out.items():
            if not rows: continue
            rows=sorted(rows)[:self.k]; ws=[1/(d+1e-6) for d,_ in rows]
            pred[p]=sum(w*x for w,(_,x) in zip(ws,rows))/sum(ws)
        return pred

class AmortizedController:
    """M8: experience fast path.

    If prior experience is sufficiently strong, PRISM skips the expensive probe
    entirely. Otherwise it falls back to the existing controller. This tests
    whether meta-reasoning can amortize itself over a stream of related tasks.
    """
    def __init__(self,memory): self.memory=memory
    def run(self,instance,controller):
        t0=perf_counter(); sig=self.memory.signature(instance); policies=controller._eligible(instance); pred=self.memory.predict(sig,policies)
        fast=False; chosen=None
        if len(pred)>=2:
            ordered=sorted(pred.items(),key=lambda x:x[1]); best,second=ordered[0],ordered[1]
            margin=(second[1]-best[1])/max(second[1],1e-9)
            # Strong separation permits a zero-probe fast path.
            if margin>=0.20:
                chosen=best[0]; fast=True
        if fast:
            from .core import dfs,bfs,astar,dijkstra,greedy_best_first
            funcs={"DFS":dfs,"BFS":bfs,"A*":astar,"Dijkstra":dijkstra,"Greedy":greedy_best_first}
            r=funcs[chosen](instance.start,instance.goal,instance.neighbors,instance.h)
            return r, {"fast_path":True,"policy":chosen,"controller_time_s":perf_counter()-t0,"predictions":pred}
        pr=controller.run(instance)
        return pr.search,{"fast_path":False,"policy":pr.decision.policy,"controller_time_s":perf_counter()-t0,"predictions":pred,"decision":pr.decision}
