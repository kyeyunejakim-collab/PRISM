from prism.benchmark import heterogeneous_suite
from prism.m15 import StructuralBandit

def test_m15_runs_without_oracle_feedback():
    inst=[x for x in heterogeneous_suite(1,31) if x.objective=='shortest_path'][0]
    r,total,action,bucket,mode=StructuralBandit().run(inst)
    assert r.found and action in {'original','compressed'}
