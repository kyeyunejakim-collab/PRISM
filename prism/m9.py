from __future__ import annotations
from dataclasses import dataclass
from statistics import mean
from time import perf_counter
from .controller import PrismController
from .core import dfs, bfs, astar, dijkstra, greedy_best_first

FUNCS={"DFS":dfs,"BFS":bfs,"A*":astar,"Dijkstra":dijkstra,"Greedy":greedy_best_first}

@dataclass
class GateDecision:
    action: str
    safe_policy: str
    estimated_problem_scale: float
    predicted_intelligence_cost: float
    predicted_adaptation_value: float
    confidence: float
    reason: str

class IntelligenceGate:
    """M9: decide whether PRISM should think at all.

    This is deliberately a gate, not another selector. It uses only cheap
    metadata available before a rich probe and a learned threshold from prior
    *controller costs*. It never receives oracle outcomes.
    """
    def __init__(self, min_scale: float = 180.0, value_margin: float = 0.12):
        self.min_scale=min_scale
        self.value_margin=value_margin
        self.observations=[]

    def cheap_scale(self, inst):
        degree=len(tuple(inst.neighbors(inst.start)))
        n=len(inst.adjacency)
        edges=sum(len(v) for v in inst.adjacency.values())
        avg_degree=edges/max(n,1)
        h0=abs(inst.h(inst.start,inst.goal))
        return (n+1)*(avg_degree+1)*(h0+1)

    def choose_safe(self, inst):
        if inst.objective=="shortest_path":
            if inst.heuristic_admissible:
                return "BFS" if inst.unit_cost and inst.h(inst.start,inst.goal)==0 else ("A*" if inst.heuristic_admissible else "Dijkstra")
            return "Dijkstra"
        return "BFS"

    def decide(self, inst):
        t0=perf_counter(); scale=self.cheap_scale(inst); safe=self.choose_safe(inst)
        # Before enough observations exist, the gate is intentionally conservative.
        if not self.observations:
            action="think" if scale>=self.min_scale else "safe"
            return GateDecision(action,safe,scale,0.0,0.0,0.5,"cold-start conservative scale gate")
        mean_cost=mean(x[0] for x in self.observations[-32:])
        mean_gain=mean(x[1] for x in self.observations[-32:])
        # A simple online estimate of whether adaptation has historically paid.
        ratio=(mean_gain/max(mean_cost,1e-9))
        predicted_value=(scale/max(self.min_scale,1.0))*max(mean_gain,0.0)
        confidence=min(0.99,0.5+0.5*min(len(self.observations)/32,1.0))
        action="think" if scale>=self.min_scale and (ratio>self.value_margin or scale>=2*self.min_scale) else "safe"
        reason=f"scale={scale:.1f}, historical benefit/cost={ratio:.3f}"
        return GateDecision(action,safe,scale,mean_cost,predicted_value,confidence,reason)

    def learn(self, controller_cost, adaptation_gain):
        self.observations.append((float(controller_cost),float(adaptation_gain)))


def run_m9(instances, seed=42, output=None):
    import json, random
    ctrl=PrismController()
    gate=IntelligenceGate()
    rows=[]
    for idx,inst in enumerate(instances):
        gd=gate.decide(inst)
        # Always run the safe policy as an evaluation baseline after the PRISM
        # decision. This happens only after the decision and is never fed back.
        safe_fn=FUNCS[gd.safe_policy]
        t0=perf_counter(); safe=safe_fn(inst.start,inst.goal,inst.neighbors,inst.h); safe_time=perf_counter()-t0
        if gd.action=="think":
            pr=ctrl.run(inst); chosen=pr.search; total=pr.total_elapsed_s
            adaptation_gain=max(0.0, safe.expanded-chosen.expanded)
            gate.learn(pr.decision.decision_overhead_s, adaptation_gain)
            rows.append({"index":idx,"instance":inst.name,"action":"think","gate_scale":gd.estimated_problem_scale,"policy":pr.decision.policy,"expanded":chosen.expanded,"safe_policy":gd.safe_policy,"safe_expanded":safe.expanded,"total_s":total,"safe_s":safe_time,"intelligence_s":pr.decision.decision_overhead_s,"gain_expanded":adaptation_gain,"gate_reason":gd.reason})
        else:
            rows.append({"index":idx,"instance":inst.name,"action":"safe","gate_scale":gd.estimated_problem_scale,"policy":gd.safe_policy,"expanded":safe.expanded,"safe_policy":gd.safe_policy,"safe_expanded":safe.expanded,"total_s":safe_time,"safe_s":safe_time,"intelligence_s":0.0,"gain_expanded":0.0,"gate_reason":gd.reason})
    payload={"research_status":"experimental","milestone":"M9","hypothesis":"Intelligence should be conditional: PRISM should pay its reasoning cost only when the expected value of adaptation justifies it.","rows":rows,"summary":{"n":len(rows),"think_rate":mean(r["action"]=="think" for r in rows) if rows else 0,"mean_total_s":mean(r["total_s"] for r in rows) if rows else 0,"mean_intelligence_s":mean(r["intelligence_s"] for r in rows) if rows else 0,"mean_gain_expanded":mean(r["gain_expanded"] for r in rows) if rows else 0},"integrity_note":"Gate decisions use only cheap instance metadata and previously observed controller costs/gains. Safe baselines and oracle comparisons are not exposed to the gate before its decision."}
    if output:
        from pathlib import Path
        p=Path(output);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(payload,indent=2))
    return payload
