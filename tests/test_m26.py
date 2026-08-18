import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from prism.benchmark import _grid, GraphInstance
from prism.core import astar
from prism.m26 import build_graph_field, astar_graph_field

def test_m26_goal_reuse_exact():
    base=_grid(20,20,.15,700,'unit','zero')
    field=build_graph_field(base)
    for goal in list(base.adjacency)[-5:]:
        inst=GraphInstance(base.name,base.adjacency,base.start,goal,base.heuristic,'shortest_path',True,True,'grid')
        b=astar(inst.start,inst.goal,inst.neighbors,inst.h)
        r=astar_graph_field(inst,field)
        assert r.cost==b.cost

def test_m26_field_goal_independent():
    base=_grid(20,20,.15,701,'unit','zero')
    field=build_graph_field(base)
    before=field.features.copy()
    for goal in list(base.adjacency)[-3:]:
        inst=GraphInstance(base.name,base.adjacency,base.start,goal,base.heuristic,'shortest_path',True,True,'grid')
        astar_graph_field(inst,field)
    assert (field.features==before).all()
