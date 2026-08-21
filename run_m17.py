import json,statistics
from pathlib import Path
from prism.benchmark import _grid
from prism.core import astar
from prism.m17 import SpeculativeIncumbent, exact_astar_with_incumbent
cases=[]
for i in range(20): cases.append(_grid(60,60,0.03,100+i,'unit','manhattan'))
for i in range(20): cases.append(_grid(60,60,0.12,300+i,'unit','manhattan'))
for i in range(20): cases.append(_grid(80,80,0.20,500+i,'unit','manhattan'))
for i in range(20): cases.append(_grid(80,80,0.30,700+i,'unit','manhattan'))
rows=[]
for inst in cases:
 plain,_=exact_astar_with_incumbent(inst,float('inf')); b=plain; m,s=SpeculativeIncumbent().run(inst)
 assert abs(b.cost-m.cost)<1e-9
 rows.append((b.elapsed_s,m.elapsed_s,b.expanded,m.expanded,s.proposal_cost,b.cost,s.pruned_by_incumbent))
summary={
 'base_time':statistics.mean(x[0] for x in rows),'m17_time':statistics.mean(x[1] for x in rows),
 'base_exp':statistics.mean(x[2] for x in rows),'m17_exp':statistics.mean(x[3] for x in rows),
 'proposal_cost_ratio':statistics.mean(x[4]/x[5] for x in rows),'pruned':statistics.mean(x[6] for x in rows)}
summary['time_change_pct']=100*(summary['m17_time']-summary['base_time'])/summary['base_time']
summary['exp_change_pct']=100*(summary['m17_exp']-summary['base_exp'])/summary['base_exp']
Path('/mnt/data/prism_work/results/benchmark_m17.json').write_text(json.dumps({'summary':summary},indent=2))
print(json.dumps(summary,indent=2))
