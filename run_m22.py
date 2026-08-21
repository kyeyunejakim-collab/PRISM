
from prism.benchmark import _grid
from prism.core import astar
from prism.m19 import LocalSpeculativeIncumbent
from prism.m22 import fit_value_model, PredictiveSelectiveIncumbent
import statistics, json, random, time, os

def make_set(seed, n, offset=0):
    fams=[
        lambda s:_grid(36,36,0.08,s,"unit","manhattan"),
        lambda s:_grid(36,36,0.20,s,"unit","manhattan"),
        lambda s:_grid(36,36,0.32,s,"unit","manhattan"),
        lambda s:_grid(36,36,0.18,s,"heterogeneous","manhattan"),
    ]
    out=[]
    for i in range(n):
        f=fams[(i+offset)%len(fams)]
        out.append(f(seed+i*17+offset*1000))
    return out

def evaluate(instances, model):
    m=PredictiveSelectiveIncumbent(model)
    rows=[]
    for inst in instances:
        b=astar(inst.start,inst.goal,inst.neighbors,inst.h)
        t0=time.perf_counter(); r,info=m.run(inst); wall=time.perf_counter()-t0
        rows.append({
            "name":inst.name,"base_exp":b.expanded,"prism_exp":r.expanded,
            "base_time":b.elapsed_s,"prism_time":wall,
            "exp_delta":r.expanded-b.expanded,"time_delta":wall-b.elapsed_s,
            "take":info["take"],"score":info["score"]
        })
    return rows

train=make_set(1000,120)
model=fit_value_model(train)
test=make_set(9000,120,1)
rows=evaluate(test,model)
print("model",model.threshold,model.trained_n)
print("take",sum(r["take"] for r in rows)/len(rows))
print("exp delta",statistics.mean(r["exp_delta"] for r in rows))
print("time delta",statistics.mean(r["time_delta"] for r in rows))
print("baseline time",statistics.mean(r["base_time"] for r in rows))
print("prism time",statistics.mean(r["prism_time"] for r in rows))
print("by take")
for take in [False,True]:
    rr=[r for r in rows if r["take"]==take]
    print(take,len(rr),statistics.mean(r["exp_delta"] for r in rr) if rr else None,statistics.mean(r["time_delta"] for r in rr) if rr else None)
json.dump({"threshold":model.threshold,"trained_n":model.trained_n,"take_rate":sum(r["take"] for r in rows)/len(rows),
"mean_exp_delta":statistics.mean(r["exp_delta"] for r in rows),"mean_time_delta":statistics.mean(r["time_delta"] for r in rows)},open("results_m22.json","w"),indent=2)
