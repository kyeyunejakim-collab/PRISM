"""M33 selectivity/profitability/regret study.
Uses frozen paired grid instances and repeated randomized method order.
Profitability is empirical: total M33 wall time < fair exact verifier on the same run.
Regret is positive excess time relative to the fair verifier; zero is clipped for
summary but raw signed regret is retained. Structural opportunity is whether a
strict-descent proposal reaches the goal (the mechanism's activation event).
"""
from __future__ import annotations
import argparse, gc, json, random, statistics, time
from prism.benchmark import _grid
from prism.m33 import SelfFinancingIncumbent
from prism.m17 import exact_astar_with_incumbent

CTRL=SelfFinancingIncumbent()

def run(inst, method):
    if method=='fair': return exact_astar_with_incumbent(inst,float('inf'))[0]
    return CTRL.run(inst)[0]

def pct(a,b): return (a/b-1)*100 if b else 0.0

def quant(vals):
    if not vals: return {'n':0}
    return {'n':len(vals),'mean':statistics.mean(vals),'median':statistics.median(vals),'stdev':statistics.stdev(vals) if len(vals)>1 else 0.0,'min':min(vals),'max':max(vals)}

def suite(p, n, repeats, seed, order_seed):
    frozen=[_grid(100,100,p,seed+i,'unit','manhattan') for i in range(n)]
    warm=_grid(30,30,p,seed+999999,'unit','manhattan')
    run(warm,'fair'); run(warm,'m33')
    rng=random.Random(order_seed)
    rows=[]
    for rep in range(repeats):
      for i,inst in enumerate(frozen):
        order=['fair','m33']; rng.shuffle(order)
        gc.disable(); ext={}; res={}
        for m in order:
          t0=time.perf_counter(); res[m]=run(inst,m); ext[m]=time.perf_counter()-t0
        gc.enable()
        r=res['m33']; activated=r.metadata.get('proposal_cost',float('inf'))<float('inf')
        signed=pct(ext['m33'],ext['fair'])
        rows.append({'rep':rep,'instance':i,'order':order,'activated':activated,'m33_s':ext['m33'],'fair_s':ext['fair'],'signed_regret_pct':signed,'positive_regret_pct':max(0,signed),'profit':signed<0,'fair_expanded':res['fair'].expanded,'m33_expanded':r.expanded,'expansion_delta':r.expanded-res['fair'].expanded,'proposal_ms':r.metadata.get('proposal_time_s',0)*1000,'m33_cost':r.cost,'fair_cost':res['fair'].cost,'cost_equal':r.cost==res['fair'].cost})
    act=[r for r in rows if r['activated']]; abst=[r for r in rows if not r['activated']]
    return {'n_instances':n,'repeats':repeats,'n_runs':len(rows),'activation_rate':len(act)/len(rows),'activation_precision_empirical':sum(r['profit'] for r in act)/len(act) if act else None,'abstention_profit_rate':sum(r['profit'] for r in abst)/len(abst) if abst else None,'activation_signed_regret_pct':quant([r['signed_regret_pct'] for r in act]),'abstention_signed_regret_pct':quant([r['signed_regret_pct'] for r in abst]),'all_signed_regret_pct':quant([r['signed_regret_pct'] for r in rows]),'activation_expansion_delta':quant([r['expansion_delta'] for r in act]),'abstention_expansion_delta':quant([r['expansion_delta'] for r in abst]),'mean_proposal_ms':statistics.mean(r['proposal_ms'] for r in rows),'cost_mismatch':sum(not r['cost_equal'] for r in rows),'raw':rows}

def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--p',type=float,nargs='+',default=[.005,.01,.02,.03,.05,.08,.15,.25]); ap.add_argument('--instances',type=int,default=50); ap.add_argument('--repeats',type=int,default=5); ap.add_argument('--seed',type=int,default=314159); ap.add_argument('--output',default='results_m33_selectivity.json'); a=ap.parse_args()
 out={'methodology':{'paired_frozen_instances':True,'randomized_order':True,'warmup':True,'repeats':a.repeats,'profit_definition':'m33 total wall time < fair exact verifier total wall time on same run','regret_definition':'signed percentage excess: (m33/fair - 1)*100','structural_activation':'M33 strict-descent proposal reaches goal','cost_preservation_required':True},'suites':{}}
 for j,p in enumerate(a.p):
  print('running',p,flush=True); out['suites'][f'p{p:.3f}']=suite(p,a.instances,a.repeats,a.seed+j*10000,9000+j*17)
  s=out['suites'][f'p{p:.3f}']; print({k:s[k] for k in ('activation_rate','activation_precision_empirical','abstention_profit_rate','activation_signed_regret_pct','abstention_signed_regret_pct','cost_mismatch')},flush=True)
 json.dump(out,open(a.output,'w'),indent=2)
if __name__=='__main__': main()
