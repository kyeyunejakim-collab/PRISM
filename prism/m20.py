from __future__ import annotations
from dataclasses import dataclass
from time import perf_counter
import heapq
from .benchmark import GraphInstance
from .m17 import exact_astar_with_incumbent

@dataclass
class BeamProposalStats:
    proposed: bool
    proposal_cost: float
    proposal_time_s: float
    proposal_expanded: int
    pruned_by_incumbent: int

class SpeculativeBeamVerifier:
    """M20: bounded speculative beam proposes an incumbent; exact A* verifies.

    The proposer is deliberately capped. It can improve the incumbent without
    becoming a second full search. The verifier preserves exact shortest-path
    correctness because the proposal is only an upper bound.
    """
    def __init__(self,beam_width=4,budget=96): self.beam_width=beam_width; self.budget=budget
    def propose(self,inst):
        t0=perf_counter(); frontier=[(inst.h(inst.start,inst.goal),0.0,inst.start,[inst.start])]; seen={inst.start}; expanded=0
        while frontier and expanded<self.budget:
            nxt=[]
            for _,g,u,path in frontier:
                expanded+=1
                if u==inst.goal: return path,g,perf_counter()-t0,expanded
                for v,w in inst.neighbors(u):
                    if v in seen: continue
                    seen.add(v); ng=g+w; nxt.append((ng+inst.h(v,inst.goal),ng,v,path+[v]))
            nxt.sort(key=lambda x:(x[0],x[1])); frontier=nxt[:self.beam_width]
        return None,float('inf'),perf_counter()-t0,expanded
    def run(self,inst):
        if inst.objective!='shortest_path' or not inst.heuristic_admissible:
            r,_=exact_astar_with_incumbent(inst,float('inf')); return r,BeamProposalStats(False,float('inf'),0,0,0)
        path,cost,pt,pex=self.propose(inst)
        if path is None:
            r,_=exact_astar_with_incumbent(inst,float('inf')); r.elapsed_s+=pt
            return r,BeamProposalStats(False,float('inf'),pt,pex,0)
        r,pruned=exact_astar_with_incumbent(inst,cost,path); r.elapsed_s+=pt
        r.metadata.update({'controller':'PRISM-M20','proposal_cost':cost,'proposal_time_s':pt,'proposal_expanded':pex,'pruned_by_incumbent':pruned})
        return r,BeamProposalStats(True,cost,pt,pex,pruned)
