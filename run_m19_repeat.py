import json,statistics,random
from pathlib import Path
from prism.benchmark import _grid
from prism.m19 import LocalSpeculativeIncumbent
from prism.m17 import exact_astar_with_incumbent
cases=[]
for i in range(12): cases.append(_grid(60,60,0.03,100+i,'unit','manhattan'))
for i in range(12): cases.append(_grid(60,60,0.12,300+i,'unit','manhattan'))
for i in range(12): cases.append(_grid(80,80,0.20,500+i,'unit','manhattan'))
for i in range(12): cases.append(_grid(80,80,0.30,700+i,'unit','manhattan'))
reps=[]
for rep in range(5):
 order=list(range(len(cases))); random.Random(9900+rep).shuffle(order); bt=[]; mt=[]; be=[]; me=[]; pr=[]
 for idx in order:
  inst=cases[idx]; b,_=exact_astar_with_incumbent(inst,float('inf')); m,s=LocalSpeculativeIncumbent().run(inst)
  assert abs(b.cost-m.cost)<1e-9
  bt.append(b.elapsed_s); mt.append(m.elapsed_s); be.append(b.expanded); me.append(m.expanded); pr.append(s.proposed)
 reps.append({'base':statistics.mean(bt),'m19':statistics.mean(mt),'base_exp':statistics.mean(be),'m19_exp':statistics.mean(me),'proposal_rate':statistics.mean(pr)})
summary={'reps':reps,'base':statistics.mean(r['base'] for r in reps),'m19':statistics.mean(r['m19'] for r in reps),'base_exp':statistics.mean(r['base_exp'] for r in reps),'m19_exp':statistics.mean(r['m19_exp'] for r in reps),'proposal_rate':statistics.mean(r['proposal_rate'] for r in reps)}
summary['time_change_pct']=100*(summary['m19']-summary['base'])/summary['base']; summary['exp_change_pct']=100*(summary['m19_exp']-summary['base_exp'])/summary['base_exp']
Path('/mnt/data/prism_work/results/benchmark_m19_repeat.json').write_text(json.dumps(summary,indent=2)); print(json.dumps(summary,indent=2))
