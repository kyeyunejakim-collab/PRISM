from prism.benchmark import heterogeneous_suite, suite
from prism.m9 import IntelligenceGate
from prism.controller import PrismController
from prism.core import dfs,bfs,astar,dijkstra,greedy_best_first
from statistics import mean
from time import perf_counter
FUNCS={'DFS':dfs,'BFS':bfs,'A*':astar,'Dijkstra':dijkstra,'Greedy':greedy_best_first}
instances=suite(8,900)+heterogeneous_suite(8,1200)

for threshold in [0,5000,10000,20000,50000,100000,200000]:
    gate=IntelligenceGate(min_scale=threshold); ctrl=PrismController(); rows=[]
    for inst in instances:
        gd=gate.decide(inst); fn=FUNCS[gd.safe_policy]
        t=perf_counter(); safe=fn(inst.start,inst.goal,inst.neighbors,inst.h); safe_t=perf_counter()-t
        if gd.action=='think':
            pr=ctrl.run(inst); total=pr.total_elapsed_s; gain=max(0,safe.expanded-pr.search.expanded)
            gate.learn(pr.decision.decision_overhead_s,gain)
            rows.append((total,safe_t,pr.search.expanded,safe.expanded,True,pr.decision.decision_overhead_s))
        else:
            rows.append((safe_t,safe_t,safe.expanded,safe.expanded,False,0.0))
    print(threshold, 'think',mean(r[4] for r in rows), 'total',mean(r[0] for r in rows), 'safe',mean(r[1] for r in rows), 'delta',mean(r[0]-r[1] for r in rows), 'exp_delta',mean(r[2]-r[3] for r in rows), 'int',mean(r[5] for r in rows))
