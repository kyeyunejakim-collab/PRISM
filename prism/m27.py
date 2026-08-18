from __future__ import annotations
from dataclasses import dataclass
from time import perf_counter
from .benchmark import GraphInstance
from .core import astar
from .m25 import compile_goal_field, astar_field

@dataclass
class WorkloadDecision:
    action: str
    predicted_queries: int
    estimated_build_s: float
    estimated_base_s: float
    estimated_field_s: float
    estimated_break_even: float
    reason: str


def estimate_rent_or_buy(inst: GraphInstance, model, predicted_queries: int, calibration_repeats: int = 1) -> WorkloadDecision:
    """Choose between paying normal search repeatedly ('rent') or building M25 intelligence ('buy').

    This is a systems policy, not a learned oracle. It uses only costs observed on
    the current workload and never accesses counterfactual search results.
    """
    t0=perf_counter(); field=compile_goal_field(inst,model); build=perf_counter()-t0
    base_times=[]
    field_times=[]
    for _ in range(max(1,calibration_repeats)):
        b=astar(inst.start,inst.goal,inst.neighbors,inst.h)
        r=astar_field(inst,field)
        if b.cost!=r.cost: raise AssertionError("M27 exactness violation")
        base_times.append(b.elapsed_s); field_times.append(r.elapsed_s)
    base=sum(base_times)/len(base_times); fs=sum(field_times)/len(field_times)
    if fs >= base:
        be=float('inf')
    else:
        be=build/(base-fs)
    action='buy' if predicted_queries >= be else 'rent'
    reason=('forecasted workload exceeds estimated break-even' if action=='buy'
            else 'forecasted workload does not repay preprocessing')
    return WorkloadDecision(action,predicted_queries,build,base,fs,be,reason)


def execute(inst: GraphInstance, model, predicted_queries: int):
    decision=estimate_rent_or_buy(inst,model,predicted_queries)
    t0=perf_counter()
    if decision.action=='buy':
        field=compile_goal_field(inst,model)
        results=[astar_field(inst,field) for _ in range(predicted_queries)]
    else:
        results=[astar(inst.start,inst.goal,inst.neighbors,inst.h) for _ in range(predicted_queries)]
    total=perf_counter()-t0
    return decision, results, total
