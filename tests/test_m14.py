from prism.benchmark import heterogeneous_suite
from prism.m14 import corridor_compress, StructuralPRISM
from prism.core import astar,dijkstra


def test_m14_preserves_shortest_path_cost():
    inst=[x for x in heterogeneous_suite(2,17) if x.objective=='shortest_path'][0]
    base=(astar if inst.heuristic_admissible else dijkstra)(inst.start,inst.goal,inst.neighbors,inst.h)
    comp,stats=corridor_compress(inst)
    r=(astar if inst.heuristic_admissible else dijkstra)(comp.start,comp.goal,comp.neighbors,comp.h)
    assert base.found and r.found
    assert abs(base.cost-r.cost)<1e-9


def test_m14_is_structural_not_algorithm_selection():
    inst=[x for x in heterogeneous_suite(1,19) if x.objective=='shortest_path'][0]
    r,stats,total=StructuralPRISM().run(inst)
    assert r.found
    assert r.metadata['controller']=='PRISM-SS-M14'
