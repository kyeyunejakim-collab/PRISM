from prism.benchmark import heterogeneous_suite
from prism.core import astar,dijkstra
from prism.m15 import StructuralBandit
from statistics import mean
import json,pathlib,random

def evaluate(instances_per_family=30,seed=42,output='results/benchmark_m15.json'):
    insts=[x for x in heterogeneous_suite(instances_per_family,seed) if x.objective=='shortest_path']
    random.Random(seed).shuffle(insts); warm=len(insts)//2
    ctrl=StructuralBandit(epsilon=.15,min_samples=2); rows=[]
    for i,inst in enumerate(insts):
        base=(astar if inst.heuristic_admissible else dijkstra)(inst.start,inst.goal,inst.neighbors,inst.h)
        r,total,action,bucket,mode=ctrl.run(inst)
        rows.append({'index':i,'phase':'warmup' if i<warm else 'heldout','instance':inst.name,'action':action,'bucket':bucket,'mode':mode,'baseline_time_s':base.elapsed_s,'total_time_s':total,'time_delta_s':total-base.elapsed_s,'baseline_expanded':base.expanded,'expanded':r.expanded,'expanded_delta':r.expanded-base.expanded,'cost_equal':abs(base.cost-r.cost)<1e-9})
    held=[x for x in rows if x['phase']=='heldout']
    payload={'research_status':'experimental','milestone':'M15','hypothesis':'Chosen-action-only experience can learn when a structural representation change repays its own cost.','rows':rows,'summary':{'n':len(rows),'heldout_n':len(held),'heldout_mean_time_delta_s':mean(x['time_delta_s'] for x in held),'heldout_mean_expanded_delta':mean(x['expanded_delta'] for x in held),'heldout_cost_preservation_rate':mean(x['cost_equal'] for x in held),'heldout_compressed_rate':mean(x['action']=='compressed' for x in held),'action_counts':{a:sum(x['action']==a for x in held) for a in ['original','compressed']}},'integrity_note':'The controller sees only the outcome of the representation it actually executes. Baseline counterfactual results are computed only after the decision for evaluation.'}
    pathlib.Path(output).write_text(json.dumps(payload,indent=2)); return payload
if __name__=='__main__': print(evaluate()['summary'])
