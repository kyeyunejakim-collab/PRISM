
from dataclasses import dataclass
from time import perf_counter
import math
from .m25 import compile_goal_field, astar_field
from .core import astar
from .benchmark import GraphInstance

@dataclass
class OptionDecision:
    action: str
    samples: int
    remaining: int
    build_s: float
    mean_delta_s: float
    std_delta_s: float
    lower_delta_s: float
    expected_net_s: float
    reason: str

def _query(inst, start):
    q=GraphInstance(inst.name, inst.adjacency, start, inst.goal, inst.heuristic,
                    inst.objective, inst.heuristic_admissible, inst.unit_cost, inst.domain)
    return q

def decide_after_samples(inst, model, starts, confidence_z=1.64):
    """Sequential rent/buy decision using only observed prefix queries.

    Positive delta means field search is faster. The decision buys only when a
    conservative lower confidence bound on per-query savings times remaining
    workload exceeds measured build cost. No counterfactual outcomes are used
    after the decision point.
    """
    n=len(starts)
    if n < 2:
        return OptionDecision("rent",n,0,0,0,0,0,0,"insufficient evidence")
    t0=perf_counter(); field=compile_goal_field(inst,model); build=perf_counter()-t0
    deltas=[]
    for s in starts:
        q=_query(inst,s)
        b=astar(q.start,q.goal,q.neighbors,q.h)
        f=astar_field(q,field)
        if abs(b.cost-f.cost)>1e-9: raise AssertionError("exactness violation")
        deltas.append(b.elapsed_s-f.elapsed_s)
    mean=sum(deltas)/n
    std=(sum((x-mean)**2 for x in deltas)/(n-1))**0.5 if n>1 else 0
    se=std/math.sqrt(n)
    lower=mean-confidence_z*se
    remaining=0
    # caller sets horizon externally; this function only returns sample stats
    return build,mean,std,lower

def choose(inst, model, sample_starts, remaining, confidence_z=1.64):
    build,mean,std,lower=decide_after_samples(inst,model,sample_starts,confidence_z)
    expected=lower*remaining-build
    buy=remaining>0 and expected>0
    return OptionDecision("buy" if buy else "rent",len(sample_starts),remaining,build,mean,std,lower,expected,
                          "conservative lower-bound savings repay build cost" if buy else
                          "uncertainty-adjusted savings do not repay build cost")
