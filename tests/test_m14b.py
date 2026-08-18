from prism.benchmark import heterogeneous_suite
from prism.m14 import LazyStructuralAStar
from prism.core import astar,dijkstra

def test_lazy_structural_preserves_cost():
    inst=[x for x in heterogeneous_suite(1,23) if x.objective=='shortest_path'][0]
    b=(astar if inst.heuristic_admissible else dijkstra)(inst.start,inst.goal,inst.neighbors,inst.h)
    r=LazyStructuralAStar().run(inst)
    assert b.found and r.found and abs(b.cost-r.cost)<1e-9
