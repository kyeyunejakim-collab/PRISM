from __future__ import annotations
from dataclasses import dataclass
from time import perf_counter
from .benchmark import GraphInstance
from .core import SearchResult, astar
from .m17 import exact_astar_with_incumbent

@dataclass
class M33Stats:
    activated: bool
    proposal_cost: float
    proposal_steps: int
    proposal_time_s: float
    pruned_by_incumbent: int
    abstain_reason: str

class SelfFinancingIncumbent:
    """M33: monotone, self-financing incumbent proposal.

    The proposal is deliberately narrower than M19: it may move only to a
    strictly lower admissible heuristic value. This bounds proposal length by
    h(start) on unit-cost grids and causes immediate abstention at a local
    heuristic plateau/minimum. The proposal is never trusted; exact A* verifies
    the resulting incumbent.
    """
    name='PRISM-M33'
    def run(self, inst: GraphInstance):
        if inst.objective!='shortest_path' or not inst.heuristic_admissible or not inst.unit_cost:
            r,_=exact_astar_with_incumbent(inst,float('inf'))
            return r,M33Stats(False,float('inf'),0,0.0,0,'contract-not-eligible')
        t0=perf_counter(); cur=inst.start; seen={cur}; proposal_path=[cur]; cost=0.0; steps=0; current_h=inst.h(cur,inst.goal)
        while cur!=inst.goal:
            choices=[]
            for v,w in inst.neighbors(cur):
                if v in seen: continue
                hv=inst.h(v,inst.goal)
                if hv < current_h:
                    choices.append((hv,v))
            if not choices:
                ptime=perf_counter()-t0
                r,_=exact_astar_with_incumbent(inst,float('inf'))
                r.elapsed_s += ptime
                r.metadata.update({'controller':self.name,'proposal_time_s':ptime,'abstain_reason':'no-strict-descent'})
                return r,M33Stats(False,float('inf'),steps,ptime,0,'no-strict-descent')
            hv,nxt=min(choices,key=lambda x:(x[0],x[1]))
            cur=nxt; seen.add(cur); proposal_path.append(cur); cost+=1.0; steps+=1; current_h=hv
        ptime=perf_counter()-t0
        r,pruned=exact_astar_with_incumbent(inst,cost,proposal_path)
        r.elapsed_s += ptime
        r.metadata.update({'controller':self.name,'proposal_cost':cost,'proposal_time_s':ptime,'pruned_by_incumbent':pruned})
        return r,M33Stats(True,cost,steps,ptime,pruned,'reached-goal')
