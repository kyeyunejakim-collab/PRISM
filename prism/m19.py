from __future__ import annotations
from dataclasses import dataclass
from time import perf_counter
import heapq
from .core import SearchResult
from .benchmark import GraphInstance
from .m17 import exact_astar_with_incumbent

@dataclass
class LocalProposalStats:
    proposed: bool
    proposal_cost: float
    proposal_steps: int
    proposal_time_s: float
    pruned_by_incumbent: int

class LocalSpeculativeIncumbent:
    """M19: ultra-cheap local speculative incumbent.

    Rather than running a full greedy search, walk toward the goal by selecting
    the neighbor with the smallest heuristic, forbidding revisits. The proposal
    is never trusted; exact A* verifies it. This tests whether a tiny proposal
    can retain enough incumbent benefit to pay for itself.
    """
    def run(self, inst:GraphInstance, max_steps=None):
        if inst.objective!='shortest_path' or not inst.heuristic_admissible or not inst.unit_cost:
            r,_=exact_astar_with_incumbent(inst,float('inf'))
            return r,LocalProposalStats(False,float('inf'),0,0.0,0)
        t0=perf_counter(); cur=inst.start; seen={cur}; path=[cur]; cost=0.0
        max_steps=max_steps or max(4,len(inst.adjacency)*2)
        while cur!=inst.goal and len(path)<max_steps:
            choices=[(inst.h(v,inst.goal),v) for v,w in inst.neighbors(cur) if v not in seen]
            if not choices: break
            _,nxt=min(choices,key=lambda x:x[0]); path.append(nxt); seen.add(nxt); cost+=1.0; cur=nxt
        ptime=perf_counter()-t0
        if cur!=inst.goal:
            r,_=exact_astar_with_incumbent(inst,float('inf'))
            r.metadata['controller']='PRISM-M19'; return r,LocalProposalStats(False,float('inf'),len(path),ptime,0)
        r,pruned=exact_astar_with_incumbent(inst,cost,path)
        r.elapsed_s += ptime
        r.metadata.update({'controller':'PRISM-M19','proposal_cost':cost,'proposal_time_s':ptime,'pruned_by_incumbent':pruned})
        return r,LocalProposalStats(True,cost,len(path)-1,ptime,pruned)
