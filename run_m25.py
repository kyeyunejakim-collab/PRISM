
from prism.benchmark import _grid, GraphInstance
from prism.core import astar
from prism.m23 import fit_path_affinity
from prism.m25 import compile_goal_field, astar_field
import random,time,statistics,json
def make(seed):
    return _grid(60,60,0.18,seed,"unit","manhattan")
# training from other graphs
train=[_grid(40,40,0.12,1000+i,"unit","manhattan") for i in range(30)]
model=fit_path_affinity(train)
out=[]
for gi in range(5):
    base=make(9000+gi)
    nodes=list(base.adjacency.keys()); rng=random.Random(77+gi)
    starts=rng.sample([n for n in nodes if n!=base.goal],20)
    t0=time.perf_counter(); field=compile_goal_field(base,model); compile_time=time.perf_counter()-t0
    bt=[]; mt=[]
    for s in starts:
        inst=GraphInstance(base.name,base.adjacency,s,base.goal,
                           base.heuristic,
                           "shortest_path",True,True,"grid")
        b=astar(inst.start,inst.goal,inst.neighbors,inst.h)
        r=astar_field(inst,(field[0],field[1]))
        bt.append(b); mt.append(r)
    out.append({"graph":gi,"compile_time":compile_time,
                "base_time":statistics.mean(x.elapsed_s for x in bt),
                "m25_time":statistics.mean(x.elapsed_s for x in mt),
                "base_exp":statistics.mean(x.expanded for x in bt),
                "m25_exp":statistics.mean(x.expanded for x in mt),
                "cost_mismatch":sum(a.cost!=b.cost for a,b in zip(bt,mt))})
print(json.dumps(out,indent=2))
print("amortized total baseline",sum(x["base_time"] for x in out)*20)
print("amortized total m25",sum(x["compile_time"]+x["m25_time"]*20 for x in out))
open("results_m25.json","w").write(json.dumps(out,indent=2))
