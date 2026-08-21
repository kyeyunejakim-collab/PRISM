"""PRISM cost-aware action-selection research instrument.

The central post-M33 question is whether PRISM can purchase an intervention
only when its expected benefit can justify observation + decision + intervention
+ verification + remaining-search cost.  This module deliberately does not
hide an unvalidated policy behind the word 'adaptive'.  A frozen empirical
rule may be supplied; unmatched cases fall back to exact A*.
"""
from __future__ import annotations
from dataclasses import dataclass
from time import perf_counter_ns
from typing import Any, Literal
from .benchmark import GraphInstance
from .episode import EpisodeRecorder
from .m17 import SpeculativeIncumbent
from .m33 import SelfFinancingIncumbent
from .core import SearchResult, astar

Action = Literal["A*", "M17", "M33"]

@dataclass(frozen=True)
class ProbeFeatures:
    expanded:int; generated:int; peak_frontier:int
    mean_branching:float; dead_end_fraction:float; duplicate_rate:float
    frontier_growth:float; strict_descent_fraction:float
    strict_descent_start:float; start_degree:int; start_h:float
    unit_cost:bool; admissible:bool; shortest_path:bool

@dataclass(frozen=True)
class PolicyRule:
    action:Action
    min_mean_branching:float; max_mean_branching:float
    min_dead_end_fraction:float; max_dead_end_fraction:float
    min_frontier_growth:float; max_frontier_growth:float
    min_strict_descent_fraction:float; max_strict_descent_fraction:float
    confidence:float; expected_net_s:float

@dataclass
class SelectionDecision:
    action:Action; confidence:float; reason:str
    features:ProbeFeatures; observation_ns:int; decision_ns:int
    rule_id:str; predicted_net_s:float

@dataclass
class SelectorResult:
    search:SearchResult; decision:SelectionDecision; episode:dict[str,Any]


def bounded_probe(inst:GraphInstance,budget:int=32)->ProbeFeatures:
    """A bounded structural observation; it never intentionally solves the task."""
    from collections import deque
    q=deque([(inst.start,0)]); seen={inst.start}; expanded=generated=1; peak=1
    branches=[]; dead=duplicates=edges=strict=0; strict_total=0; samples=[]
    while q and expanded<budget:
        u,_=q.popleft(); nbrs=list(inst.neighbors(u)); expanded+=0
        branches.append(len(nbrs)); samples.append(len(q))
        if not nbrs: dead+=1
        hu=inst.h(u,inst.goal)
        for v,_w in nbrs:
            edges+=1
            if inst.h(v,inst.goal)<hu: strict+=1
            if v in seen: duplicates+=1
            else: seen.add(v); q.append((v,0)); generated+=1
        strict_total+=len(nbrs); expanded+=1; peak=max(peak,len(q))
    start_nbrs=list(inst.neighbors(inst.start)); start_h=inst.h(inst.start,inst.goal)
    strict_start=sum(inst.h(v,inst.goal)<start_h for v,_ in start_nbrs)
    first=samples[0] if samples else 0; last=samples[-1] if samples else 0
    return ProbeFeatures(
        expanded=min(expanded,budget), generated=generated, peak_frontier=peak,
        mean_branching=sum(branches)/max(len(branches),1),
        dead_end_fraction=dead/max(expanded,1), duplicate_rate=duplicates/max(edges,1),
        frontier_growth=(last-first)/max(abs(first),1),
        strict_descent_fraction=strict/max(strict_total,1),
        strict_descent_start=strict_start/max(len(start_nbrs),1), start_degree=len(start_nbrs), start_h=start_h,
        unit_cost=inst.unit_cost, admissible=inst.heuristic_admissible, shortest_path=inst.objective=="shortest_path")

class CostAwareSelector:
    """Transparent selector with an explicit abstention-to-A* safety default."""
    def __init__(self,rules:list[PolicyRule]|None=None,probe_budget:int=32):
        self.rules=rules or []; self.probe_budget=max(8,probe_budget)
    @classmethod
    def from_json(cls,path:str)->"CostAwareSelector":
        import json
        raw=json.load(open(path,encoding="utf-8"))
        return cls([PolicyRule(**r) for r in raw.get("rules",[])],int(raw.get("probe_budget",32)))
    def choose(self,inst,features,obs_ns):
        t0=perf_counter_ns(); allowed={"A*"}
        if features.shortest_path and features.admissible:
            allowed.add("M17")
            if features.unit_cost: allowed.add("M33")
        for idx,r in enumerate(self.rules):
            if r.action not in allowed: continue
            if (r.min_mean_branching<=features.mean_branching<=r.max_mean_branching and
                r.min_dead_end_fraction<=features.dead_end_fraction<=r.max_dead_end_fraction and
                r.min_frontier_growth<=features.frontier_growth<=r.max_frontier_growth and
                r.min_strict_descent_fraction<=features.strict_descent_fraction<=r.max_strict_descent_fraction):
                dn=perf_counter_ns()-t0
                return SelectionDecision(r.action,r.confidence,"validated frozen empirical rule",features,obs_ns,dn,f"R{idx}",r.expected_net_s)
        dn=perf_counter_ns()-t0
        return SelectionDecision("A*",.99,"no validated profitable intervention rule matched",features,obs_ns,dn,"fallback-ASTAR",0.0)
    def run(self,inst:GraphInstance,instance_id:str|None=None)->SelectorResult:
        iid=instance_id or inst.name; ep=EpisodeRecorder(iid,metadata={"selector":"PRISM-CAS-1","actions":["A*","M17","M33"]})
        with ep.phase("observation"):
            t0=perf_counter_ns(); features=bounded_probe(inst,self.probe_budget); obs_ns=perf_counter_ns()-t0
        with ep.phase("decision"):
            decision=self.choose(inst,features,obs_ns)
        # The concrete interventions already include their exact verification.
        # We split their measured runtime into proposal/intervention and the
        # exact verifier using the mechanism's own proposal-time telemetry.
        if decision.action=="M33":
            t=perf_counter_ns(); result,stats=SelfFinancingIncumbent().run(inst); total=perf_counter_ns()-t
            proposal=int(max(0.0,stats.proposal_time_s)*1e9); exact=max(0,total-proposal)
            ep.record.set_phase("intervention",proposal); ep.record.set_phase("verification",exact)
        elif decision.action=="M17":
            t=perf_counter_ns(); result,stats=SpeculativeIncumbent().run(inst); total=perf_counter_ns()-t
            proposal=int(max(0.0,stats.proposal_time_s)*1e9); exact=max(0,total-proposal)
            ep.record.set_phase("intervention",proposal); ep.record.set_phase("verification",exact)
        else:
            ep.record.set_phase("intervention",0)
            ep.record.set_phase("verification",0)
            t=perf_counter_ns(); result=astar(inst.start,inst.goal,inst.neighbors,inst.h); exact=perf_counter_ns()-t
            ep.record.set_phase("fallback",exact)
        ep.record.set_phase("remaining_search",0)
        ep.record.action=decision.action
        rec=ep.finish().to_dict()
        result.metadata.update({"controller":"PRISM-CAS-1","selected_action":decision.action,"selection_rule":decision.rule_id,"selection_reason":decision.reason,"selection_confidence":decision.confidence,"predicted_net_value_s":decision.predicted_net_s,"episode":rec})
        return SelectorResult(result,decision,rec)
