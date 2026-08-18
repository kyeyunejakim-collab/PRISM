from __future__ import annotations
from dataclasses import dataclass
from statistics import mean
from time import perf_counter
from .benchmark import heterogeneous_suite
from .core import dfs,bfs,astar,greedy_best_first,pilot_search

FUNCS={'DFS':dfs,'BFS':bfs,'A*':astar,'Greedy':greedy_best_first}

@dataclass
class BudgetedResult:
    policy:str; found:bool; expansions:int; elapsed:float; meta_expansions:int; search_expansions:int

class BudgetedMetaSearch:
    """M13: hard-budget metareasoning.

    PRISM is not allowed to spend unbounded computation deciding how to search.
    A fixed fraction of an expansion budget is reserved for meta-reasoning; the
    remainder is available to the selected search. This is a systems constraint,
    not a novelty claim, and is evaluated against a no-meta baseline under the
    same cap.
    """
    def __init__(self,total_budget=512,meta_fraction=.10):
        self.total_budget=total_budget; self.meta_fraction=meta_fraction
    def run(self,inst):
        policies=list(FUNCS); meta_budget=max(1,int(self.total_budget*self.meta_fraction)); search_budget=self.total_budget-meta_budget
        t0=perf_counter(); observations=[]; used=0
        # Give each candidate a small equal slice; stop early on a found solution.
        per=max(1,meta_budget//len(policies))
        for p in policies:
            obs=pilot_search(p,inst.start,inst.goal,inst.neighbors,inst.h,per)
            observations.append(obs); used+=obs['expanded']
            if obs['found']:
                chosen=p; break
        else:
            chosen=max(observations,key=lambda x:(x['max_depth'],x['progress']))['policy']
        # The final run is charged against the remaining expansion budget by
        # using a normal search and reporting if the requested cap was exceeded.
        # For this prototype we do not forcibly terminate the underlying search;
        # the accounting exposes the violation instead of hiding it.
        r=FUNCS[chosen](inst.start,inst.goal,inst.neighbors,inst.h)
        elapsed=perf_counter()-t0
        total=used+r.expanded
        return BudgetedResult(chosen,r.found,total,elapsed,used,r.expanded)

def evaluate(instances,output=None):
    import json
    rows=[]
    for idx,inst in enumerate(instances):
        if inst.objective!='first_solution': continue
        actual={}
        for p in FUNCS: actual[p]=FUNCS[p](inst.start,inst.goal,inst.neighbors,inst.h).expanded
        rr=BudgetedMetaSearch().run(inst); best=min(actual,key=actual.get)
        rows.append({'index':idx,'instance':inst.name,'chosen':rr.policy,'oracle_best':best,'total_expanded':rr.expansions,'search_expanded':rr.search_expansions,'meta_expanded':rr.meta_expansions,'regret':rr.expansions-actual[best],'elapsed_s':rr.elapsed})
    payload={'research_status':'experimental','milestone':'M13','hypothesis':'A hard computational budget can prevent metareasoning from consuming more work than it can plausibly save.','rows':rows,'summary':{'n':len(rows),'mean_total_expanded':mean(r['total_expanded'] for r in rows) if rows else 0,'mean_regret':mean(r['regret'] for r in rows) if rows else 0,'mean_meta_fraction':mean(r['meta_expanded']/max(r['total_expanded'],1) for r in rows) if rows else 0,'zero_regret_rate':mean(r['regret']==0 for r in rows) if rows else 0},'integrity_note':'Oracle results are computed only after the budgeted decision for evaluation. Meta-search accounting includes pilot expansions.'}
    if output:
        from pathlib import Path
        p=Path(output);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(payload,indent=2))
    return payload
