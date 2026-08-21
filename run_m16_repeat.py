import json, statistics, random
from pathlib import Path
from prism.benchmark import _grid
from prism.core import astar
from prism.m16 import MorphologyGatedAStar

cases=[]
for i in range(10): cases.append(_grid(60,60,0.03,100+i,'unit','manhattan'))
for i in range(10): cases.append(_grid(60,60,0.12,300+i,'unit','manhattan'))
for i in range(10): cases.append(_grid(80,80,0.20,500+i,'unit','manhattan'))
for i in range(10): cases.append(_grid(80,80,0.30,700+i,'unit','manhattan'))
reps=[]
for rep in range(5):
    order=list(range(len(cases))); random.Random(9000+rep).shuffle(order)
    br=[]; mr=[]
    for idx in order:
        inst=cases[idx]
        b=astar(inst.start,inst.goal,inst.neighbors,inst.h)
        m,stats,_=MorphologyGatedAStar(min_chain=4).run(inst)
        assert abs(b.cost-m.cost)<1e-9
        br.append(b.elapsed_s); mr.append(m.elapsed_s)
    reps.append({'base_mean':statistics.mean(br),'m16_mean':statistics.mean(mr),'base_median':statistics.median(br),'m16_median':statistics.median(mr)})
summary={'repetitions':reps,'mean_base':statistics.mean(r['base_mean'] for r in reps),'mean_m16':statistics.mean(r['m16_mean'] for r in reps),'median_base':statistics.median(r['base_mean'] for r in reps),'median_m16':statistics.median(r['m16_mean'] for r in reps)}
summary['mean_change_pct']=100*(summary['mean_m16']-summary['mean_base'])/summary['mean_base']
Path('/mnt/data/prism_work/results/benchmark_m16_repeat.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2))
