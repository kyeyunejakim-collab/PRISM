import json,statistics
from pathlib import Path
from prism.benchmark import _grid
from prism.m20 import SpeculativeBeamVerifier
from prism.m17 import exact_astar_with_incumbent
families=[]
for mode,hmode in [('unit','manhattan'),('heterogeneous','manhattan')]:
 for size,p,base in [(60,.03,100),(60,.12,300),(80,.20,500),(80,.30,700)]:
  for i in range(12): families.append(_grid(size,size,p,base+i,mode,hmode))
rows=[]
for inst in families:
 b,_=exact_astar_with_incumbent(inst,float('inf')); m,s=SpeculativeBeamVerifier(4,96).run(inst)
 assert abs(b.cost-m.cost)<1e-9
 rows.append({'name':inst.name,'bt':b.elapsed_s,'mt':m.elapsed_s,'be':b.expanded,'me':m.expanded,'prop':s.proposed,'pc':s.proposal_cost,'bc':b.cost,'pe':s.proposal_expanded})
summary={'bt':statistics.mean(r['bt'] for r in rows),'mt':statistics.mean(r['mt'] for r in rows),'be':statistics.mean(r['be'] for r in rows),'me':statistics.mean(r['me'] for r in rows),'prop':statistics.mean(r['prop'] for r in rows),'pe':statistics.mean(r['pe'] for r in rows)}
summary['time_change_pct']=100*(summary['mt']-summary['bt'])/summary['bt'];summary['exp_change_pct']=100*(summary['me']-summary['be'])/summary['be']
Path('/mnt/data/prism_work/results/benchmark_m20.json').write_text(json.dumps({'summary':summary,'rows':rows},indent=2));print(json.dumps(summary,indent=2))
