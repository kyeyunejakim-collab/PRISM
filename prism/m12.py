from __future__ import annotations
from dataclasses import dataclass
from time import perf_counter
from statistics import mean
from .benchmark import GraphInstance
from .core import dfs,bfs,astar,dijkstra,greedy_best_first
from .controller import PrismController
from .core import pilot_search

FUNCS={'DFS':dfs,'BFS':bfs,'A*':astar,'Dijkstra':dijkstra,'Greedy':greedy_best_first}

@dataclass
class RaceResult:
    policy:str
    found:bool
    expansions:int
    elapsed:float
    rounds:int

class ProgressRace:
    """M12 exploratory: bounded progress racing for first-solution search.

    This is intentionally framed as a falsifiable baseline against known
    portfolio/racing ideas, not as a novelty claim. Each policy receives a
    growing expansion budget. The race stops as soon as one policy finds a
    solution; otherwise the strongest observed progress wins the final slot.
    """
    def __init__(self, quantum=16, max_rounds=4): self.quantum=quantum; self.max_rounds=max_rounds
    def run(self,inst):
        policies=['DFS','BFS','A*','Greedy']; total_exp=0; t0=perf_counter(); best=None; rounds=0
        for r in range(1,self.max_rounds+1):
            rounds=r
            observations=[]
            budget=self.quantum*(2**(r-1))
            for p in policies:
                obs=pilot_search(p,inst.start,inst.goal,inst.neighbors,inst.h,budget)
                total_exp+=obs['expanded']
                observations.append(obs)
                if obs['found']:
                    elapsed=perf_counter()-t0
                    return RaceResult(p,True,total_exp,elapsed,r)
            best=max(observations,key=lambda x:(x['progress'],x['max_depth']))
        # Complete the best observed policy once. This is charged to the race.
        p=best['policy']; t=perf_counter(); res=FUNCS[p](inst.start,inst.goal,inst.neighbors,inst.h); elapsed=perf_counter()-t0
        return RaceResult(p,res.found,total_exp+res.expanded,elapsed,rounds)

def evaluate(instances,output=None):
    import json
    rows=[]
    for idx,inst in enumerate(instances):
        if inst.objective!='first_solution': continue
        actual={}; times={}
        for p in FUNCS:
            t=perf_counter(); r=FUNCS[p](inst.start,inst.goal,inst.neighbors,inst.h); times[p]=perf_counter()-t; actual[p]=r.expanded
        t=perf_counter(); rr=ProgressRace().run(inst); total_time=perf_counter()-t
        best=min(actual,key=actual.get)
        rows.append({'index':idx,'instance':inst.name,'chosen':rr.policy,'oracle_best':best,'race_found':rr.found,'race_expanded':rr.expansions,'oracle_best_expanded':actual[best],'regret':rr.expansions-actual[best],'elapsed_s':total_time,'oracle_best_time':times[best],'rounds':rr.rounds})
    payload={'research_status':'experimental','milestone':'M12','hypothesis':'Online progress racing can outperform a fixed first-solution policy when search regimes are heterogeneous, provided the racing overhead is bounded.','rows':rows,'summary':{'n':len(rows),'mean_regret':mean(r['regret'] for r in rows) if rows else 0,'mean_elapsed_s':mean(r['elapsed_s'] for r in rows) if rows else 0,'mean_oracle_best_time':mean(r['oracle_best_time'] for r in rows) if rows else 0,'zero_regret_rate':mean(r['regret']==0 for r in rows) if rows else 0},'integrity_note':'The oracle is used only after the race for evaluation. Race decisions use only bounded progress observations from policies that actually ran.'}
    if output:
        from pathlib import Path
        p=Path(output);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(payload,indent=2))
    return payload
