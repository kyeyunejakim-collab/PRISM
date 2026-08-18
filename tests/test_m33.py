from prism.benchmark import heterogeneous_suite
from prism.m33 import SelfFinancingIncumbent

def test_m33_preserves_exact_cost_and_contracts():
    c=SelfFinancingIncumbent()
    for inst in heterogeneous_suite(4,42):
        r,s=c.run(inst)
        assert r.found
        if inst.objective=='shortest_path':
            # baseline comparison is intentionally small; exactness is the hard invariant
            from prism.core import astar
            b=astar(inst.start,inst.goal,inst.neighbors,inst.h)
            assert r.cost==b.cost
        else:
            assert not s.activated
