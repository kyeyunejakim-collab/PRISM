import json,statistics,random
from pathlib import Path
from prism.benchmark import _grid
from prism.m17 import SpeculativeIncumbent, exact_astar_with_incumbent
families=[]
for mode,hmode in [('unit','manhattan'),('heterogeneous','manhattan'),('heterogeneous','zero')]:
 for size,p,base in [(60,.05,1000),(80,.12,2000),(100,.20,3000),(100,.30,4000)]:
  for i in range(10): families.append(_grid(size,size,p,base+i,mode,hmode))
rows=[]
for inst in families:
 b,_=exact_astar_with_incumbent(inst,float('inf')); m,s=SpeculativeIncumbent().run(inst)
 assert abs(b.cost-m.cost)<1e-9
 rows.append({'name':inst.name,'base_time':b.elapsed_s,'m17_time':m.elapsed_s,'base_exp':b.expanded,'m17_exp':m.expanded,'proposal_ratio':s.proposal_cost/b.cost if s.proposed else None,'pruned':s.pruned_by_incumbent})
# per family
summary={
 'base_time':statistics.mean(r['base_time'] for r in rows),'m17_time':statistics.mean(r['m17_time'] for r in rows),
 'base_exp':statistics.mean(r['base_exp'] for r in rows),'m17_exp':statistics.mean(r['m17_exp'] for r in rows),
 'proposal_ratio':statistics.mean(r['proposal_ratio'] for r in rows if r['proposal_ratio'] is not None),
 'pruned':statistics.mean(r['pruned'] for r in rows)}
summary['time_change_pct']=100*(summary['m17_time']-summary['base_time'])/summary['base_time']; summary['exp_change_pct']=100*(summary['m17_exp']-summary['base_exp'])/summary['base_exp']
Path('/mnt/data/prism_work/results/benchmark_m18.json').write_text(json.dumps({'summary':summary,'rows':rows},indent=2)); print(json.dumps(summary,indent=2))
