from __future__ import annotations
import json,random,statistics
from pathlib import Path
from prism.benchmark import grid_instance
from prism.core import astar
from prism.m17 import SpeculativeIncumbent
from prism.m33 import SelfFinancingIncumbent
from prism.selector import bounded_probe
ACTIONS=("A*","M17","M33")
def med(x): return statistics.median(x)
def run(i,a):
 if a=="A*": return astar(i.start,i.goal,i.neighbors,i.h)
 if a=="M17": return SpeculativeIncumbent().run(i)[0]
 return SelfFinancingIncumbent().run(i)[0]
def main():
 rows=[]
 for seed in range(700,820):
  rng=random.Random(seed); p=rng.choice([.02,.05,.10,.15,.20,.25]); size=rng.choice([20,24,28,32]); i=grid_instance(size,size,p,seed); f=bounded_probe(i,32); ts={a:[] for a in ACTIONS}
  for rep in range(5):
   order=list(ACTIONS); random.Random(seed*100+rep).shuffle(order)
   for a in order: ts[a].append(run(i,a).elapsed_s)
  ms={a:med(v) for a,v in ts.items()}; diffs={a:[x-y for x,y in zip(ts[a],ts["A*"])] for a in ("M17","M33")}
  # Conservative label: intervention must have negative median paired delta.
  action="A*"
  for a in ("M33","M17"):
   if med(diffs[a])<0 and ms[a]<ms[action]: action=a
  rows.append({"seed":seed,"action":action,"ratio":f.strict_descent_fraction,"branch":f.mean_branching,"dead":f.dead_end_fraction,"growth":f.frontier_growth,"net":ms["A*"]-ms[action]})
 # Use coarse bins; require a repeated majority before promoting a rule.
 cells={}
 for r in rows:
  key=(min(4,int(r["branch"])),min(4,max(0,int((r["dead"])*5))),min(4,max(-2,int(r["growth"]))),min(4,int(r["ratio"]*5)))
  cells.setdefault(key,[]).append(r)
 rules=[]
 for key,rs in cells.items():
  if len(rs)<5: continue
  counts={a:sum(x["action"]==a for x in rs) for a in ACTIONS}; a=max(counts,key=counts.get)
  if a=="A*" or counts[a]<max(4,int(.7*len(rs))): continue
  b,d,g,r=key
  rules.append({"action":a,"min_mean_branching":b,"max_mean_branching":b+1,"min_dead_end_fraction":d/5,"max_dead_end_fraction":(d+1)/5,"min_frontier_growth":g,"max_frontier_growth":g+1,"min_strict_descent_fraction":r/5,"max_strict_descent_fraction":(r+1)/5,"confidence":counts[a]/len(rs),"expected_net_s":med([x["net"] for x in rs if x["action"]==a])})
 out={"version":1,"probe_budget":32,"calibration_seed_range":[700,819],"rules":rules,"principle":"unmatched cases fall back to exact A*"}
 Path("results/selector_policy.json").write_text(json.dumps(out,indent=2)); Path("results/selector_calibration.json").write_text(json.dumps(rows,indent=2)); print(json.dumps({"rows":len(rows),"rules":len(rules)},indent=2))
if __name__=="__main__": main()
