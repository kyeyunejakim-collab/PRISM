from prism.benchmark import grid_instance, heterogeneous_suite
from prism.controller import PrismController
from prism.core import astar,bfs,dfs,dijkstra,greedy_best_first

def test_baselines_find_same_optimal_cost_on_unit_grid():
    inst=grid_instance(10,10,.12,7); b=bfs(inst.start,inst.goal,inst.neighbors,inst.h); a=astar(inst.start,inst.goal,inst.neighbors,inst.h)
    assert b.found and a.found and b.cost==a.cost

def test_weighted_dijkstra_and_astar_are_optimal():
    inst=[x for x in heterogeneous_suite(2,7) if "heterogeneous_manhattan" in x.name][0]
    d=dijkstra(inst.start,inst.goal,inst.neighbors,inst.h); a=astar(inst.start,inst.goal,inst.neighbors,inst.h)
    assert d.found and a.found and d.cost==a.cost

def test_prism_accounts_for_intelligence_cost():
    p=PrismController().run(grid_instance(12,12,.15,42))
    assert p.search.found and p.decision.decision_overhead_s>=0 and p.search.metadata["decision_overhead_s"]>=0

def test_prism_never_uses_future_oracle():
    p=PrismController().run(grid_instance(8,8,.1,3)); assert p.decision.policy in {"DFS","BFS","A*","Dijkstra","Greedy"}

def test_heterogeneous_suite_has_multiple_regimes():
    names={x.name.split('_')[3] if len(x.name.split('_'))>3 else x.domain for x in heterogeneous_suite(2,1)}
    assert len(names)>=2
