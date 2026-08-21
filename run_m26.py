import sys, json
from pathlib import Path
from time import perf_counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from prism.benchmark import _grid, GraphInstance
from prism.core import astar
from prism.m26 import build_graph_field, astar_graph_field


def one(seed, goals_n=20):
    base=_grid(60,60,.18,seed,'unit','zero')
    field_t0=perf_counter(); field=build_graph_field(base); field_build=perf_counter()-field_t0
    goals=list(base.adjacency)[-goals_n:]
    base_rows=[]; m26_rows=[]
    import heapq
    def fair_dijkstra(inst):
        t=perf_counter(); heap=[(0.0,0,inst.start)]; g={inst.start:0.}; exp=0; c=0
        while heap:
            cost,_,n=heapq.heappop(heap)
            if cost!=g[n]: continue
            exp+=1
            if n==inst.goal: break
            for v,w in inst.neighbors(n):
                ng=cost+w
                if ng<g.get(v,float("inf")):
                    g[v]=ng; c+=1; heapq.heappush(heap,(ng,c,v))
        from types import SimpleNamespace
        return SimpleNamespace(cost=g.get(inst.goal,float("inf")),elapsed_s=perf_counter()-t,expanded=exp)

    for goal in goals:
        inst=GraphInstance(base.name,base.adjacency,base.start,goal,base.heuristic,'shortest_path',True,True,'grid')
        b=fair_dijkstra(inst); r=astar_graph_field(inst,field)
        assert r.cost==b.cost
        base_rows.append((b.elapsed_s,b.expanded)); m26_rows.append((r.elapsed_s,r.expanded))
    bt=sum(x[0] for x in base_rows); mt=field_build+sum(x[0] for x in m26_rows)
    return {'seed':seed,'field_build':field_build,'queries':len(goals),'base_time':bt,'m26_search_time':sum(x[0] for x in m26_rows),'m26_total':mt,'base_expanded':sum(x[1] for x in base_rows),'m26_expanded':sum(x[1] for x in m26_rows)}

rows=[one(900+i,20) for i in range(5)]
print(json.dumps(rows,indent=2))
print(json.dumps({'avg':{k:sum(r[k] for r in rows)/len(rows) for k in rows[0] if k!='seed'}},indent=2))
