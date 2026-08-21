import json, statistics
from prism.benchmark import heterogeneous_suite, _grid, GraphInstance
from prism.core import astar
from prism.m33 import SelfFinancingIncumbent


def evaluate(suite, repeats=7):
    out=[]; ctrl=SelfFinancingIncumbent()
    for rep in range(repeats):
        bt=be=mt=me=0.0; act=0; prop=0; prune=0; eligible=0
        for inst in suite:
            b=astar(inst.start,inst.goal,inst.neighbors,inst.h)
            r,s=ctrl.run(inst)
            bt+=b.elapsed_s; be+=b.expanded; mt+=r.elapsed_s; me+=r.expanded
            act+=s.activated; prop+=s.proposal_time_s; prune+=s.pruned_by_incumbent
            eligible += int(inst.objective=='shortest_path' and inst.heuristic_admissible and inst.unit_cost)
        out.append({'rep':rep,'time_change_pct':(mt/bt-1)*100,'exp_change_pct':(me/be-1)*100,'activation':act/len(suite),'proposal_ms_per_instance':prop/len(suite)*1000,'pruned':prune,'eligible':eligible})
    return out

if __name__=='__main__':
    small=heterogeneous_suite(12,42)
    large=[]
    for i in range(48):
        large.append(_grid(100,100,0.15,10000+i,'unit','manhattan'))
    res={'heterogeneous_60':evaluate(heterogeneous_suite(12,42),7),'large_100x100_48':evaluate(large,5)}
    print(json.dumps(res,indent=2))
    open('results_m33.json','w').write(json.dumps(res,indent=2))
