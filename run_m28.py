
import sys,random,json,statistics
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from prism.benchmark import _grid, GraphInstance
from prism.m23 import fit_path_affinity
from prism.m25 import compile_goal_field, astar_field
from prism.core import astar
from prism.m28 import choose

train=[_grid(40,40,.12,1000+i,'unit','manhattan') for i in range(20)]
model=fit_path_affinity(train)

def run(seed,horizon=30,sample_n=5):
    base=_grid(60,60,.18,seed,'unit','manhattan')
    rng=random.Random(seed+991)
    nodes=list(base.adjacency)
    starts=rng.sample([n for n in nodes if n!=base.goal],horizon)
    samples=starts[:sample_n]; future=starts[sample_n:]
    decision=choose(base,model,samples,len(future))
    rent=0.; buy=0.
    # Fair realized totals: sample cost + future policy cost. Buy includes measured build once.
    for s in samples:
        q=GraphInstance(base.name,base.adjacency,s,base.goal,base.heuristic,'shortest_path',True,True,'grid')
        rent += astar(q.start,q.goal,q.neighbors,q.h).elapsed_s
    if decision.action=='buy':
        field=compile_goal_field(base,model)
        # include actual build approximately by compiling again for clean accounting
        import time
        t=time.perf_counter(); field=compile_goal_field(base,model); build=time.perf_counter()-t
        for s in future:
            q=GraphInstance(base.name,base.adjacency,s,base.goal,base.heuristic,'shortest_path',True,True,'grid')
            buy += astar_field(q,field).elapsed_s
        policy_total=rent+build+buy
    else:
        for s in future:
            q=GraphInstance(base.name,base.adjacency,s,base.goal,base.heuristic,'shortest_path',True,True,'grid')
            rent += astar(q.start,q.goal,q.neighbors,q.h).elapsed_s
        policy_total=rent
    # Oracle reference for this realized workload, using either rent or buy totals.
    # We report both pure strategies using same starts.
    pure_rent=0.
    for s in starts:
        q=GraphInstance(base.name,base.adjacency,s,base.goal,base.heuristic,'shortest_path',True,True,'grid')
        pure_rent += astar(q.start,q.goal,q.neighbors,q.h).elapsed_s
    import time
    t=time.perf_counter(); field=compile_goal_field(base,model); build=time.perf_counter()-t
    pure_buy=build
    for s in starts:
        q=GraphInstance(base.name,base.adjacency,s,base.goal,base.heuristic,'shortest_path',True,True,'grid')
        pure_buy += astar_field(q,field).elapsed_s
    return {'seed':seed,'action':decision.action,'samples':sample_n,'remaining':len(future),
            'lower_delta_s':decision.lower_delta_s,'build_s':decision.build_s,
            'policy_s':policy_total,'pure_rent_s':pure_rent,'pure_buy_s':pure_buy,
            'best_pure_s':min(pure_rent,pure_buy)}

rows=[run(1200+i) for i in range(10)]
for r in rows: r['regret_vs_best_pct']=100*(r['policy_s']-r['best_pure_s'])/r['best_pure_s']
print(json.dumps(rows,indent=2))
print(json.dumps({'mean_policy':statistics.mean(r['policy_s'] for r in rows),
                  'mean_best':statistics.mean(r['best_pure_s'] for r in rows),
                  'mean_regret_pct':statistics.mean(r['regret_vs_best_pct'] for r in rows),
                  'buy_rate':statistics.mean(r['action']=='buy' for r in rows)},indent=2))
Path('results_m28.json').write_text(json.dumps(rows,indent=2))
