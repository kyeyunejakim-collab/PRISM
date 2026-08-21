import json,statistics,random
from pathlib import Path
from prism.benchmark import _grid
from prism.m17 import SpeculativeIncumbent, exact_astar_with_incumbent
cases=[]
for i in range(12): cases.append(_grid(60,60,0.03,100+i,'unit','manhattan'))
for i in range(12): cases.append(_grid(60,60,0.12,300+i,'unit','manhattan'))
for i in range(12): cases.append(_grid(80,80,0.20,500+i,'unit','manhattan'))
for i in range(12): cases.append(_grid(80,80,0.30,700+i,'unit','manhattan'))
reps=[]
for rep in range(5):
 order=list(range(len(cases))); random.Random(8000+rep).shuffle(order); bts=[]; mts=[]; bes=[]; mes=[]
 for idx in order:
  inst=cases[idx]; b,_=exact_astar_with_incumbent(inst,float('inf')); m,_=SpeculativeIncumbent().run(inst)
  assert abs(b.cost-m.cost)<1e-9
  bts.append(b.elapsed_s); mts.append(m.elapsed_s); bes.append(b.expanded); mes.append(m.expanded)
 reps.append({'base':statistics.mean(bts),'m17':statistics.mean(mts),'base_exp':statistics.mean(bes),'m17_exp':statistics.mean(mes)})
summary={'reps':reps,'base':statistics.mean(r['base'] for r in reps),'m17':statistics.mean(r['m17'] for r in reps),'base_exp':statistics.mean(r['base_exp'] for r in reps),'m17_exp':statistics.mean(r['m17_exp'] for r in reps)}
summary['time_change_pct']=100*(summary['m17']-summary['base'])/summary['base']; summary['exp_change_pct']=100*(summary['m17_exp']-summary['base_exp'])/summary['base_exp']
Path('/mnt/data/prism_work/results/benchmark_m17_repeat.json').write_text(json.dumps(summary,indent=2)); print(json.dumps(summary,indent=2))
