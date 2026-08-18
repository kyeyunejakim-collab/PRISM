from __future__ import annotations
from dataclasses import dataclass
from statistics import mean
from time import perf_counter
from .controller import PrismController
from .memory import ExperienceMemory
from .core import dfs,bfs,astar,dijkstra,greedy_best_first

FUNCS={'DFS':dfs,'BFS':bfs,'A*':astar,'Dijkstra':dijkstra,'Greedy':greedy_best_first}

@dataclass
class Gate:
    action:str
    policy:str
    confidence:float
    margin:float
    reason:str

class SelectiveExperienceController:
    """M10: invoke intelligence only when cheap experience is uncertain.

    The gate is intentionally abstention-based: high-confidence historical
    evidence takes the cheap path; low-confidence cases purchase full PRISM
    reasoning. Outcomes are learned only from the chosen policy.
    """
    def __init__(self, k=7, min_rows=10, margin=0.18):
        self.memory=ExperienceMemory(k=k)
        self.min_rows=min_rows
        self.margin=margin
        self.ctrl=PrismController(memory=self.memory)

    def cheap_features(self, inst):
        n=len(inst.adjacency); edges=sum(len(v) for v in inst.adjacency.values())
        degrees=[len(v) for v in inst.adjacency.values()]
        avg=sum(degrees)/max(n,1); mx=max(degrees or [0])
        return (float(n),float(edges),float(avg),float(mx),float(len(tuple(inst.neighbors(inst.start)))),float(inst.h(inst.start,inst.goal)),float(inst.objective=='shortest_path'),float(inst.unit_cost),float(inst.heuristic_admissible))

    def _predict(self, inst):
        policies=self.ctrl._eligible(inst)
        # Reuse the transparent kNN memory but on richer, zero-search graph
        # descriptors. This is deliberately not an ML black box.
        pred=self.memory.predict(self.cheap_features(inst),policies)
        finite={p:v for p,v in pred.items() if v< float('inf')}
        if len(finite)<2: return None
        ordered=sorted(finite.items(),key=lambda x:x[1])
        margin=(ordered[1][1]-ordered[0][1])/max(ordered[1][1],1e-9)
        return ordered[0][0],margin,finite

    def gate(self,inst):
        pred=self._predict(inst)
        if pred is None:
            return Gate('think',None,0.0,0.0,'insufficient experience; abstain')
        policy,margin,allp=pred
        confidence=min(.99,.5+.5*min(len(self.memory.rows)/50,1))
        if margin>=self.margin and len(self.memory.rows)>=self.min_rows:
            return Gate('cheap',policy,confidence,margin,'high-confidence experience; skip full controller')
        return Gate('think',policy,confidence,margin,'uncertain experience; invoke full controller')

    def run(self,inst):
        gate=self.gate(inst)
        if gate.action=='cheap':
            t0=perf_counter(); r=FUNCS[gate.policy](inst.start,inst.goal,inst.neighbors,inst.h); cost=perf_counter()-t0
            return r,gate,cost
        t0=perf_counter(); pr=self.ctrl.run(inst); cost=perf_counter()-t0
        return pr.search,gate,cost

    def learn(self,inst,policy,result,total_cost):
        self.memory.add(self.cheap_features(inst),policy,result.expanded,total_cost)


def run_m10(instances, output=None):
    import json, random
    from pathlib import Path
    ctrl=SelectiveExperienceController(); rows=[]
    for idx,inst in enumerate(instances):
        # Evaluate the gate before oracle computation. Oracle is strictly post-hoc.
        r,gate,total=ctrl.run(inst)
        eligible=ctrl.ctrl._eligible(inst)
        base={p:FUNCS[p](inst.start,inst.goal,inst.neighbors,inst.h) for p in eligible}
        best=min(base.items(),key=lambda kv:(not kv[1].found,kv[1].expanded))[0]
        rows.append({'index':idx,'instance':inst.name,'phase':'warmup' if idx<len(instances)//2 else 'heldout','action':gate.action,'policy':r.metadata.get('policy',gate.policy),'confidence':gate.confidence,'margin':gate.margin,'expanded':r.expanded,'total_s':total,'oracle_best':best,'regret':base[r.metadata.get('policy',gate.policy)].expanded-base[best].expanded})
        ctrl.learn(inst,r.metadata.get('policy',gate.policy),r,total)
    held=[r for r in rows if r['phase']=='heldout']
    payload={'research_status':'experimental','milestone':'M10','hypothesis':'Selective abstention can amortize PRISM by invoking expensive reasoning only when cheap experience is uncertain.','rows':rows,'summary':{'heldout_n':len(held),'heldout_think_rate':mean(r['action']=='think' for r in held) if held else 0,'heldout_mean_regret':mean(r['regret'] for r in held) if held else 0,'heldout_mean_total_s':mean(r['total_s'] for r in held) if held else 0,'cheap_rate':mean(r['action']=='cheap' for r in held) if held else 0},'integrity_note':'Oracle baseline outcomes are computed only after the gate/controller decision and never enter experience memory.'}
    if output:
        p=Path(output);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(payload,indent=2))
    return payload
