from prism.benchmark import _grid, heterogeneous_suite
from prism.m19 import LocalSpeculativeIncumbent
from prism.m17 import exact_astar_with_incumbent

def test_local_speculation_preserves_optimal_cost():
    for inst in [_grid(30,30,0.08,11,'unit','manhattan'), _grid(30,30,0.20,22,'unit','manhattan')]:
        base,_=exact_astar_with_incumbent(inst,float('inf'))
        r,_=LocalSpeculativeIncumbent().run(inst)
        assert r.found and abs(r.cost-base.cost)<1e-9

def test_non_unit_falls_back_safely():
    inst=_grid(35,35,0.12,33,'heterogeneous','manhattan')
    base,_=exact_astar_with_incumbent(inst,float('inf'))
    r,s=LocalSpeculativeIncumbent().run(inst)
    assert not s.proposed
    assert abs(r.cost-base.cost)<1e-9
