import json,statistics,random
from pathlib import Path
from prism.benchmark import heterogeneous_suite
from prism.m19 import LocalSpeculativeIncumbent
from prism.m17 import exact_astar_with_incumbent
cases=heterogeneous_suite(20,42)
reps=[]
for rep in range(7):
 order=list(range(len(cases))); random.Random(12000+rep).shuffle(order); bt=[];mt=[];be=[];me=[];pr=[]
 for idx in order:
  inst=cases[idx]
  if inst.objective!='shortest_path': continue
  b,_=exact_astar_with_incumbent(inst,float('inf')); m,s=LocalSpeculativeIncumbent().run(inst)
  bt.append(b.elapsed_s);mt.append(m.elapsed_s);be.append(b.expanded);me.append(m.expanded);pr.append(s.proposed)
 reps.append({'bt':statistics.mean(bt),'mt':statistics.mean(mt),'be':statistics.mean(be),'me':statistics.mean(me),'pr':statistics.mean(pr)})
summary={'reps':reps,'bt':statistics.mean(r['bt'] for r in reps),'mt':statistics.mean(r['mt'] for r in reps),'be':statistics.mean(r['be'] for r in reps),'me':statistics.mean(r['me'] for r in reps),'pr':statistics.mean(r['pr'] for r in reps)}
summary['time_change_pct']=100*(summary['mt']-summary['bt'])/summary['bt'];summary['exp_change_pct']=100*(summary['me']-summary['be'])/summary['be']
Path('/mnt/data/prism_work/results/benchmark_m21_repeat.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
