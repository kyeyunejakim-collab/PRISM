from prism.benchmark import grid_instance, heterogeneous_suite
from prism.selector import CostAwareSelector, bounded_probe
from prism.core import astar

def test_probe_is_bounded():
 i=grid_instance(24,24,.2,42); f=bounded_probe(i,16); assert f.expanded<=16; assert 0<=f.strict_descent_fraction<=1

def test_selector_preserves_shortest_path_correctness():
 s=CostAwareSelector()
 for i in heterogeneous_suite(2,42):
  r=s.run(i).search
  if i.objective=="shortest_path":
   b=astar(i.start,i.goal,i.neighbors,i.h); assert r.found==b.found; assert r.cost==b.cost
