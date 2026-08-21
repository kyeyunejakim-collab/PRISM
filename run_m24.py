
from prism.benchmark import _grid
from prism.core import astar
from prism.m23 import fit_path_affinity
from prism.m24 import compile_score_field, astar_compiled
import statistics,time,json
def make(seed,n):
    fams=[lambda s:_grid(40,40,0.08,s,"unit","manhattan"),
          lambda s:_grid(40,40,0.20,s,"unit","manhattan"),
          lambda s:_grid(40,40,0.30,s,"unit","manhattan"),
          lambda s:_grid(40,40,0.18,s,"heterogeneous","manhattan")]
    return [fams[i%4](seed+i*23) for i in range(n)]
out=[]
for rep in range(5):
    tr=make(1000+rep*100,80); te=make(9000+rep*100,80); model=fit_path_affinity(tr)
    rows=[]
    for inst in te:
        b=astar(inst.start,inst.goal,inst.neighbors,inst.h)
        t=time.perf_counter(); field=compile_score_field(inst,model); r=astar_compiled(inst,field); total=time.perf_counter()-t
        rows.append((b,r,total))
    out.append({"rep":rep,"base_exp":statistics.mean(x[0].expanded for x in rows),
                "m24_exp":statistics.mean(x[1].expanded for x in rows),
                "exp_delta":statistics.mean(x[1].expanded-x[0].expanded for x in rows),
                "base_time":statistics.mean(x[0].elapsed_s for x in rows),
                "m24_total":statistics.mean(x[2] for x in rows),
                "time_delta":statistics.mean(x[2]-x[0].elapsed_s for x in rows),
                "cost_mismatch":sum(x[1].cost!=x[0].cost for x in rows)})
print(json.dumps(out,indent=2))
print("agg",statistics.mean(x["exp_delta"] for x in out),statistics.mean(x["time_delta"] for x in out))
open("results_m24_repeats.json","w").write(json.dumps(out,indent=2))
