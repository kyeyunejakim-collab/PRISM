
from prism.benchmark import _grid
from prism.core import astar
from prism.m22 import fit_value_model, PredictiveSelectiveIncumbent
import statistics, time, json
def make_set(seed,n):
    fams=[
        lambda s:_grid(40,40,0.05,s,"unit","manhattan"),
        lambda s:_grid(40,40,0.15,s,"unit","manhattan"),
        lambda s:_grid(40,40,0.28,s,"unit","manhattan"),
        lambda s:_grid(40,40,0.18,s,"heterogeneous","manhattan"),
    ]
    return [fams[i%4](seed+i*31) for i in range(n)]
allrep=[]
for rep in range(5):
    train=make_set(10000+rep*1000,100)
    test=make_set(50000+rep*1000,100)
    model=fit_value_model(train)
    m=PredictiveSelectiveIncumbent(model)
    rows=[]
    for inst in test:
        b=astar(inst.start,inst.goal,inst.neighbors,inst.h)
        t=time.perf_counter(); r,info=m.run(inst); wall=time.perf_counter()-t
        rows.append((b.expanded,r.expanded,b.elapsed_s,wall,info["take"]))
    allrep.append({
        "rep":rep,
        "take_rate":sum(x[4] for x in rows)/len(rows),
        "exp_delta":statistics.mean(x[1]-x[0] for x in rows),
        "time_delta":statistics.mean(x[3]-x[2] for x in rows),
        "base_time":statistics.mean(x[2] for x in rows),
        "prism_time":statistics.mean(x[3] for x in rows),
        "base_exp":statistics.mean(x[0] for x in rows),
        "prism_exp":statistics.mean(x[1] for x in rows)
    })
print(json.dumps(allrep,indent=2))
print("aggregate exp",statistics.mean(x["exp_delta"] for x in allrep))
print("aggregate time",statistics.mean(x["time_delta"] for x in allrep))
open("results_m22_repeats.json","w").write(json.dumps(allrep,indent=2))
