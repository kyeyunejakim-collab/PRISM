
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from prism.benchmark import _grid, GraphInstance
from prism.core import astar
from prism.m22 import fit_value_model, PredictiveSelectiveIncumbent
from prism.m23 import fit_path_affinity
from prism.m24 import compile_score_field, astar_compiled
from prism.m25 import compile_goal_field, astar_field

def test_m22_exact():
    train=[_grid(16,16,.15,100+i,"unit","manhattan") for i in range(12)]
    model=fit_value_model(train)
    inst=_grid(20,20,.18,500,"unit","manhattan")
    base=astar(inst.start,inst.goal,inst.neighbors,inst.h)
    r,_=PredictiveSelectiveIncumbent(model).run(inst)
    assert r.cost==base.cost

def test_m23_exact():
    train=[_grid(16,16,.15,100+i,"unit","manhattan") for i in range(12)]
    model=fit_path_affinity(train)
    inst=_grid(20,20,.18,500,"unit","manhattan")
    base=astar(inst.start,inst.goal,inst.neighbors,inst.h)
    from prism.m23 import astar_path_affinity
    r=astar_path_affinity(inst,model)
    assert r.cost==base.cost

def test_m24_exact():
    train=[_grid(16,16,.15,100+i,"unit","manhattan") for i in range(12)]
    model=fit_path_affinity(train)
    inst=_grid(20,20,.18,500,"unit","manhattan")
    base=astar(inst.start,inst.goal,inst.neighbors,inst.h)
    r=astar_compiled(inst,compile_score_field(inst,model))
    assert r.cost==base.cost

def test_m25_multiquery_exact():
    train=[_grid(16,16,.15,100+i,"unit","manhattan") for i in range(12)]
    model=fit_path_affinity(train)
    base=_grid(24,24,.18,500,"unit","manhattan")
    field=compile_goal_field(base,model)
    starts=list(base.adjacency)[:8]
    for s in starts:
        inst=GraphInstance(base.name,base.adjacency,s,base.goal,base.heuristic,
                           "shortest_path",True,True,"grid")
        b=astar(inst.start,inst.goal,inst.neighbors,inst.h)
        r=astar_field(inst,field)
        assert r.cost==b.cost
