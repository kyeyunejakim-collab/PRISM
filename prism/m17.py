from __future__ import annotations
from dataclasses import dataclass
from time import perf_counter
import heapq
from .core import SearchResult, astar, greedy_best_first, dijkstra
from .benchmark import GraphInstance

@dataclass
class ProposalStats:
    proposed: bool
    proposal_cost: float
    proposal_time_s: float
    verification_expanded: int
    pruned_by_incumbent: int


def exact_astar_with_incumbent(inst:GraphInstance, incumbent_cost:float, incumbent_path=None):
    """Run exact A* while using a valid incumbent only as an upper bound.

    The incumbent is never trusted for correctness. With an admissible
    heuristic, A* may terminate once the smallest frontier f-value is not
    below the incumbent cost; at that point no undiscovered solution can be
    cheaper. When a valid incumbent path is supplied, it is returned rather
    than producing the misleading ``found=True, path=[]`` result used by the
    earlier prototype.
    """
    t0=perf_counter()
    h=inst.h
    heap=[(h(inst.start,inst.goal),0.0,0,inst.start)]
    g={inst.start:0.0}; parent={}; counter=0; expanded=0; generated=1; peak=1; pruned=0
    best=float(incumbent_cost)
    best_path=list(incumbent_path) if incumbent_path else None

    while heap:
        f,cost,_,u=heapq.heappop(heap)
        if cost!=g.get(u):
            continue
        if f>=best:
            pruned += 1
            if best_path is not None:
                return SearchResult(True,best_path,best,generated,expanded,peak,perf_counter()-t0,0,{'policy':'A*_incumbent'}),pruned
            continue
        expanded += 1
        if u==inst.goal:
            best=cost
            path=[]; cur=u
            while cur!=inst.start:
                path.append(cur); cur=parent[cur]
            path.append(inst.start); path.reverse()
            return SearchResult(True,path,best,generated,expanded,peak,perf_counter()-t0,0,{'policy':'A*_incumbent'}),pruned
        for v,w in inst.neighbors(u):
            ng=cost+w
            if ng>=best:
                pruned += 1
                continue
            if ng<g.get(v,float('inf')):
                g[v]=ng; parent[v]=u; counter+=1
                heapq.heappush(heap,(ng+h(v,inst.goal),ng,counter,v)); generated+=1
        peak=max(peak,len(heap))

    if best_path is not None:
        return SearchResult(True,best_path,best,generated,expanded,peak,perf_counter()-t0,0,{'policy':'A*_incumbent'}),pruned
    return SearchResult(False,[],float('inf'),generated,expanded,peak,perf_counter()-t0,0,{'policy':'A*_incumbent'}),pruned


class SpeculativeIncumbent:
    """M17: cheap candidate proposal followed by exact verification.

    The proposal is never trusted. Its only role is to provide a valid upper
    bound to an exact A* verifier. This tests a modern-AI-inspired
    propose-then-verify pattern without introducing a learned model.
    """
    def run(self,inst:GraphInstance):
        if not inst.heuristic_admissible or inst.objective!='shortest_path':
            r=astar(inst.start,inst.goal,inst.neighbors,inst.h)
            return r,ProposalStats(False,float('inf'),0.0,r.expanded,0)
        p=greedy_best_first(inst.start,inst.goal,inst.neighbors,inst.h)
        if not p.found:
            r=astar(inst.start,inst.goal,inst.neighbors,inst.h)
            return r,ProposalStats(False,float('inf'),p.elapsed_s,r.expanded,0)
        r,pruned=exact_astar_with_incumbent(inst,p.cost,p.path)
        total=r.elapsed_s+p.elapsed_s
        r.elapsed_s=total
        r.metadata.update({'controller':'PRISM-M17','proposal_cost':p.cost,'proposal_time_s':p.elapsed_s,'pruned_by_incumbent':pruned})
        return r,ProposalStats(True,p.cost,p.elapsed_s,r.expanded,pruned)
