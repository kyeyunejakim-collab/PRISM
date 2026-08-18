from __future__ import annotations
from dataclasses import dataclass
from statistics import mean
from time import perf_counter
from .benchmark import GraphInstance
from .core import dfs,bfs,astar,dijkstra,greedy_best_first
from .controller import PrismController

FUNCS={'DFS':dfs,'BFS':bfs,'A*':astar,'Dijkstra':dijkstra,'Greedy':greedy_best_first}

@dataclass(frozen=True)
class Record:
    features: tuple[float,...]
    policy_cost: dict[str,float]
    policy_time: dict[str,float]
    controller_time: float

class CounterfactualBank:
    """Offline research bank. Every training instance is fully evaluated.

    It is intentionally separated from PRISM's online experience memory. The
    bank is used only to study whether empirical value-of-information gating can
    justify metareasoning. Test instances never contribute to the bank.
    """
    def __init__(self,k=9): self.k=k; self.rows=[]
    @staticmethod
    def features(inst:GraphInstance)->tuple[float,...]:
        n=len(inst.adjacency); edges=sum(len(v) for v in inst.adjacency.values())
        deg=[len(v) for v in inst.adjacency.values()]
        return (float(n),float(edges),sum(deg)/max(n,1),max(deg or [0]),float(len(tuple(inst.neighbors(inst.start)))),float(inst.h(inst.start,inst.goal)),float(inst.objective=='shortest_path'),float(inst.unit_cost),float(inst.heuristic_admissible))
    def add(self,rec): self.rows.append(rec)
    def _dist(self,x,y):
        # Robust normalized L1 distance over mixed graph features.
        scales=(1000,5000,10,20,10,100,1,1,1)
        return sum(abs(a-b)/s for a,b,s in zip(x,y,scales))
    def estimate(self,x,eligible):
        if not self.rows: return None
        nearest=sorted(self.rows,key=lambda r:self._dist(x,r.features))[:self.k]
        out={}
        for p in eligible:
            vals=[r.policy_cost[p] for r in nearest if p in r.policy_cost]
            if vals: out[p]=sum(vals)/len(vals)
        return out

class VOIController:
    """M11: empirical value-of-information gate.

    The controller estimates whether paying for PRISM's metareasoning is likely
    to reduce search work enough to repay that metareasoning cost. Training is
    offline; held-out instances are never used to update the bank.
    """
    def __init__(self,bank:CounterfactualBank):
        self.bank=bank; self.ctrl=PrismController(memory=None)
    def eligible(self,inst): return self.ctrl._eligible(inst)
    def run(self,inst):
        x=self.bank.features(inst); elig=self.eligible(inst)
        est=self.bank.estimate(x,elig)
        if not est or len(est)<1:
            # Cold start: pay the controller because no empirical VOI estimate exists.
            t=perf_counter(); pr=self.ctrl.run(inst); return pr.search,{'action':'think','reason':'no empirical bank'},perf_counter()-t
        direct=min(est,key=est.get)
        # Estimate controller cost from nearby records; this is deliberately
        # conservative by using the upper half-ish neighbor average.
        nearest=sorted(self.bank.rows,key=lambda r:self.bank._dist(x,r.features))[:self.bank.k]
        costs=sorted(r.controller_time for r in nearest)
        meta_cost=costs[len(costs)//2] if costs else 0.0
        # VOI is the predicted gap between best direct policy and the expected
        # policy after metareasoning. We conservatively discount the gain because
        # the controller prediction is uncertain.
        spread=max(est.values())-min(est.values()) if len(est)>1 else 0.0
        # A controller can at best recover the spread; only a fraction is
        # credited as expected gain. This is a deliberately falsifiable gate.
        expected_gain=0.55*spread
        net_voi=expected_gain-meta_cost
        if net_voi<=0:
            t=perf_counter(); r=FUNCS[direct](inst.start,inst.goal,inst.neighbors,inst.h); return r,{'action':'abstain','policy':direct,'net_voi':net_voi,'meta_cost_est':meta_cost,'expected_gain':expected_gain},perf_counter()-t
        t=perf_counter(); pr=self.ctrl.run(inst); return pr.search,{'action':'think','policy':pr.search.metadata.get('policy'),'net_voi':net_voi,'meta_cost_est':meta_cost,'expected_gain':expected_gain},perf_counter()-t

def evaluate(instances,train_fraction=0.5,output=None):
    import json
    bank=CounterfactualBank(); split=max(1,int(len(instances)*train_fraction)); rows=[]
    # Offline training bank: complete counterfactual evaluation, never visible to
    # the test-time controller except through nearest-neighbour summaries.
    for inst in instances[:split]:
        elig=VOIController(bank).eligible(inst); costs={}; times={}
        for p in elig:
            t=perf_counter(); r=FUNCS[p](inst.start,inst.goal,inst.neighbors,inst.h); times[p]=perf_counter()-t; costs[p]=float(r.expanded)
        # Estimate metareasoning time by actually running the controller post-hoc.
        t=perf_counter(); _=PrismController().run(inst); ct=perf_counter()-t
        bank.add(Record(CounterfactualBank.features(inst),costs,times,ct))
    vc=VOIController(bank)
    for idx,inst in enumerate(instances[split:],start=split):
        elig=vc.eligible(inst); actual={}; actual_t={}
        for p in elig:
            t=perf_counter(); r=FUNCS[p](inst.start,inst.goal,inst.neighbors,inst.h); actual[p]=float(r.expanded); actual_t[p]=perf_counter()-t
        t=perf_counter(); r,decision,total=vc.run(inst); elapsed=perf_counter()-t
        chosen=r.metadata.get('policy') or decision.get('policy'); best=min(actual,key=actual.get)
        rows.append({'index':idx,'instance':inst.name,'action':decision.get('action'),'chosen':chosen,'best':best,'expanded':r.expanded,'oracle_best_expanded':actual[best],'regret':actual[chosen]-actual[best],'elapsed_s':elapsed,'oracle_best_time':actual_t[best],'decision':decision})
    payload={'research_status':'experimental','milestone':'M11','hypothesis':'An empirical estimate of the value of information can decide when PRISM metareasoning is worth paying for.','train_n':split,'heldout_n':len(rows),'rows':rows,'summary':{'think_rate':mean(r['action']=='think' for r in rows) if rows else 0,'mean_regret':mean(r['regret'] for r in rows) if rows else 0,'mean_elapsed_s':mean(r['elapsed_s'] for r in rows) if rows else 0,'mean_oracle_best_time':mean(r['oracle_best_time'] for r in rows) if rows else 0,'zero_regret_rate':mean(r['regret']==0 for r in rows) if rows else 0},'integrity_note':'The counterfactual bank is trained only on the first half of the deterministic stream. Held-out instances are never added to the bank. The oracle is used only for post-hoc evaluation.'}
    if output:
        from pathlib import Path
        p=Path(output); p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(payload,indent=2))
    return payload
