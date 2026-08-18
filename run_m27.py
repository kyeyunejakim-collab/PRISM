import sys,json,random,statistics
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from prism.benchmark import _grid
from prism.m23 import fit_path_affinity
from prism.m25 import compile_goal_field,astar_field
from prism.core import astar
from prism.m27 import estimate_rent_or_buy

train=[_grid(40,40,.12,1000+i,'unit','manhattan') for i in range(20)]
model=fit_path_affinity(train)
rows=[]
for horizon in [1,5,10,20,50]:
    totals=[]
    for gi in range(5):
        base=_grid(60,60,.18,9000+gi,'unit','manhattan')
        nodes=list(base.adjacency); rng=random.Random(77+gi)
        starts=rng.sample([n for n in nodes if n!=base.goal],horizon if horizon<=len(nodes)-1 else len(nodes)-1)
        # same goal, varying starts; calibrate on first workload start
        cal=base
        # Use one fixed query as workload representative; same graph/goal.
        dec=estimate_rent_or_buy(cal,model,horizon)
        # oracle totals for always rent/buy, using identical starts
        rent=0.0; buy_search=0.0
        field=compile_goal_field(base,model)
        import time
        t=time.perf_counter()
        for s in starts:
            inst=type(base)(base.name,base.adjacency,s,base.goal,base.heuristic,base.objective,base.heuristic_admissible,base.unit_cost,base.domain)
            rent += astar(inst.start,inst.goal,inst.neighbors,inst.h).elapsed_s
        rent=rent
        build_t=0.0; t=time.perf_counter(); field=compile_goal_field(base,model); build_t=time.perf_counter()-t
        for s in starts:
            inst=type(base)(base.name,base.adjacency,s,base.goal,base.heuristic,base.objective,base.heuristic_admissible,base.unit_cost,base.domain)
            buy_search += astar_field(inst,field).elapsed_s
        buy=build_t+buy_search
        totals.append({'graph':gi,'decision':dec.action,'break_even':dec.estimated_break_even,'rent':rent,'buy':buy})
    rows.append({'horizon':horizon,'graphs':totals,'decision_buy_rate':sum(x['decision']=='buy' for x in totals)/len(totals),'rent_mean':statistics.mean(x['rent'] for x in totals),'buy_mean':statistics.mean(x['buy'] for x in totals)})
print(json.dumps(rows,indent=2))
open('results_m27.json','w').write(json.dumps(rows,indent=2))
