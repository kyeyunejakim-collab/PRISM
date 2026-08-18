
from prism.benchmark import _grid
from prism.core import astar
from prism.m23 import fit_path_affinity, astar_path_affinity
import statistics,time,json
def make(seed,n):
    fams=[
        lambda s:_grid(32,32,0.08,s,"unit","manhattan"),
        lambda s:_grid(32,32,0.20,s,"unit","manhattan"),
        lambda s:_grid(32,32,0.30,s,"unit","manhattan"),
        lambda s:_grid(32,32,0.18,s,"heterogeneous","manhattan")]
    return [fams[i%4](seed+i*19) for i in range(n)]
res=[]
for rep in range(5):
    tr=make(1000+rep*100,80); te=make(9000+rep*100,80)
    model=fit_path_affinity(tr)
    rows=[]
    for inst in te:
        b=astar(inst.start,inst.goal,inst.neighbors,inst.h)
        t=time.perf_counter(); r=astar_path_affinity(inst,model); wall=time.perf_counter()-t
        rows.append((b,r,wall))
    res.append({
      "rep":rep,
      "base_exp":statistics.mean(x[0].expanded for x in rows),
      "m23_exp":statistics.mean(x[1].expanded for x in rows),
      "exp_delta":statistics.mean(x[1].expanded-x[0].expanded for x in rows),
      "base_time":statistics.mean(x[0].elapsed_s for x in rows),
      "m23_time":statistics.mean(x[2] for x in rows),
      "time_delta":statistics.mean(x[2]-x[0].elapsed_s for x in rows),
      "cost_mismatch":sum(x[1].cost!=x[0].cost for x in rows)
    })
print(json.dumps(res,indent=2))
print("agg exp",statistics.mean(x["exp_delta"] for x in res),"time",statistics.mean(x["time_delta"] for x in res))
open("results_m23_repeats.json","w").write(json.dumps(res,indent=2))
