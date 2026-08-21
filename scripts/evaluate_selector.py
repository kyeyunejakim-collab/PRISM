from __future__ import annotations
import json,random,statistics
from pathlib import Path
from prism.benchmark import grid_instance
from prism.core import astar
from prism.m17 import SpeculativeIncumbent
from prism.m33 import SelfFinancingIncumbent
from prism.selector import CostAwareSelector
A=("A*","M17","M33")
def run(i,a):
 if a=="A*": return astar(i.start,i.goal,i.neighbors,i.h)
 if a=="M17": return SpeculativeIncumbent().run(i)[0]
 return SelfFinancingIncumbent().run(i)[0]
def med(x): return statistics.median(x)
def main():
 s=CostAwareSelector.from_json("results/selector_policy.json"); rows=[]
 for seed in range(900,1020):
  rng=random.Random(seed); p=rng.choice([.02,.05,.10,.15,.20,.25]); size=rng.choice([20,24,28,32]); i=grid_instance(size,size,p,seed); ts={a:[] for a in A}; ps=[]; actions=[]
  for rep in range(5):
   order=list(A)+["PRISM"]; random.Random(seed*100+rep).shuffle(order)
   for a in order:
    if a=="PRISM":
     rr=s.run(i); ps.append(rr.search.elapsed_s); actions.append(rr.decision.action)
    else: ts[a].append(run(i,a).elapsed_s)
  m={a:med(ts[a]) for a in A}; pm=med(ps); oracle=min(m,key=m.get)
  rows.append({"seed":seed,"size":size,"p":p,"selected":max(set(actions),key=actions.count),"prism_s":pm,"astar_s":m["A*"],"m17_s":m["M17"],"m33_s":m["M33"],"oracle":oracle,"regret_s":pm-m[oracle]})
 summary={"n":len(rows),"median_regret_s":med([r["regret_s"] for r in rows]),"mean_regret_s":statistics.mean(r["regret_s"] for r in rows),"mean_vs_astar_pct":100*statistics.mean((r["prism_s"]-r["astar_s"])/r["astar_s"] for r in rows),"oracle_counts":{a:sum(r["oracle"]==a for r in rows) for a in A},"selected_counts":{a:sum(r["selected"]==a for r in rows) for a in A},"wins_vs_astar":sum(r["prism_s"]<r["astar_s"] for r in rows)}
 Path("results/selector_evaluation.json").write_text(json.dumps({"summary":summary,"rows":rows},indent=2)); print(json.dumps(summary,indent=2))
if __name__=="__main__": main()
