import json,statistics
from pathlib import Path
from prism.benchmark import heterogeneous_suite
from prism.m19 import LocalSpeculativeIncumbent
from prism.m17 import exact_astar_with_incumbent
cases=heterogeneous_suite(20,42)
rows=[]
for inst in cases:
 if inst.objective!='shortest_path': continue
 b,_=exact_astar_with_incumbent(inst,float('inf')); m,s=LocalSpeculativeIncumbent().run(inst)
 assert abs(b.cost-m.cost)<1e-9
 rows.append({'name':inst.name,'bt':b.elapsed_s,'mt':m.elapsed_s,'be':b.expanded,'me':m.expanded,'proposed':s.proposed,'domain':inst.domain,'unit':inst.unit_cost,'h_adm':inst.heuristic_admissible})
summary={'n':len(rows),'bt':statistics.mean(r['bt'] for r in rows),'mt':statistics.mean(r['mt'] for r in rows),'be':statistics.mean(r['be'] for r in rows),'me':statistics.mean(r['me'] for r in rows),'proposal_rate':statistics.mean(r['proposed'] for r in rows)}
summary['time_change_pct']=100*(summary['mt']-summary['bt'])/summary['bt'];summary['exp_change_pct']=100*(summary['me']-summary['be'])/summary['be']
Path('/mnt/data/prism_work/results/benchmark_m21.json').write_text(json.dumps({'summary':summary,'rows':rows},indent=2));print(json.dumps(summary,indent=2))
