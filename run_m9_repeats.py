from prism.benchmark import heterogeneous_suite, suite
from prism.m9 import IntelligenceGate
from prism.controller import PrismController
from prism.core import dfs,bfs,astar,dijkstra,greedy_best_first
from statistics import mean,median
from time import perf_counter
import json
FUNCS={'DFS':dfs,'BFS':bfs,'A*':astar,'Dijkstra':dijkstra,'Greedy':greedy_best_first}
thresholds=[5000,10000,15000,20000,30000,50000,100000]
all=[]
for seed in range(10):
    instances=suite(6,9000+seed*100)+heterogeneous_suite(6,12000+seed*100)
    for threshold in thresholds:
        gate=IntelligenceGate(min_scale=threshold); ctrl=PrismController(); rows=[]
        for inst in instances:
            gd=gate.decide(inst); fn=FUNCS[gd.safe_policy]
            t=perf_counter(); safe=fn(inst.start,inst.goal,inst.neighbors,inst.h); safe_t=perf_counter()-t
            if gd.action=='think':
                pr=ctrl.run(inst); total=pr.total_elapsed_s; gain=max(0,safe.expanded-pr.search.expanded)
                gate.learn(pr.decision.decision_overhead_s,gain)
                rows.append((total-safe_t,pr.search.expanded-safe.expanded,True))
            else: rows.append((0.0,0.0,False))
        all.append({'seed':seed,'threshold':threshold,'think_rate':mean(r[2] for r in rows),'time_delta':mean(r[0] for r in rows),'exp_delta':mean(r[1] for r in rows)})
print(json.dumps(all,indent=2))
with open('results/m9_repeats.json','w') as f: json.dump(all,f,indent=2)
for t in thresholds:
    x=[r for r in all if r['threshold']==t]
    print('T',t,'think',mean(r['think_rate'] for r in x),'time_delta_mean',mean(r['time_delta'] for r in x),'time_delta_median',median(r['time_delta'] for r in x),'exp_delta',mean(r['exp_delta'] for r in x))
