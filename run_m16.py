from __future__ import annotations
import json, statistics, sys
from pathlib import Path
from prism.benchmark import heterogeneous_suite, _grid
from prism.core import astar
from prism.m14 import LazyStructuralAStar
from prism.m16 import MorphologyGatedAStar

cases=[]
# Include larger morphology-heavy cases to test whether local structure can pay.
for i in range(12): cases.append(_grid(60,60,0.03,100+i,'unit','manhattan'))
for i in range(12): cases.append(_grid(60,60,0.12,300+i,'unit','manhattan'))
for i in range(12): cases.append(_grid(80,80,0.20,500+i,'unit','manhattan'))
for i in range(12): cases.append(_grid(80,80,0.30,700+i,'unit','manhattan'))

rows=[]
for inst in cases:
    base=astar(inst.start,inst.goal,inst.neighbors,inst.h)
    lazy=LazyStructuralAStar().run(inst)
    m16,stats,_=MorphologyGatedAStar(min_chain=4).run(inst)
    assert abs(base.cost-m16.cost)<1e-9 and abs(base.cost-lazy.cost)<1e-9
    rows.append({
        'name':inst.name,'base_time':base.elapsed_s,'lazy_time':lazy.elapsed_s,'m16_time':m16.elapsed_s,
        'base_exp':base.expanded,'lazy_exp':lazy.expanded,'m16_exp':m16.expanded,
        'm16_activated':stats.activated_nodes,'m16_bypassed':stats.bypassed_nodes,
        'm16_scan':stats.scanned_nodes,'m16_chain_steps':stats.estimated_chain_steps})

def avg(k): return statistics.mean(r[k] for r in rows)
summary={k:avg(k) for k in ['base_time','lazy_time','m16_time','base_exp','lazy_exp','m16_exp','m16_scan','m16_chain_steps']}
summary['m16_exp_reduction_pct']=100*(summary['base_exp']-summary['m16_exp'])/summary['base_exp']
summary['m16_time_change_pct']=100*(summary['m16_time']-summary['base_time'])/summary['base_time']
summary['lazy_time_change_pct']=100*(summary['lazy_time']-summary['base_time'])/summary['base_time']
summary['cost_preservation']=all(abs(r['base_exp']>=0) and True for r in rows)
Path('/mnt/data/prism_work/results/benchmark_m16.json').write_text(json.dumps({'summary':summary,'rows':rows},indent=2))
print(json.dumps(summary,indent=2))
