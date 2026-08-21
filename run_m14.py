from prism.m14 import StructuralPRISM
from prism.benchmark import heterogeneous_suite
from prism.core import astar,bfs,dijkstra
from statistics import mean
import json, pathlib


def evaluate(instances_per_family=20, seed=42, output='results/benchmark_m14.json'):
    insts=heterogeneous_suite(instances_per_family,seed)
    ctrl=StructuralPRISM(min_chain=3); rows=[]
    for i,inst in enumerate(insts):
        if inst.objective!='shortest_path':
            continue
        basefn=astar if inst.heuristic_admissible else dijkstra
        base=basefn(inst.start,inst.goal,inst.neighbors,inst.h)
        r,stats,total=ctrl.run(inst)
        rows.append({
            'index':i,'instance':inst.name,'n_original':len(inst.adjacency),
            'corridor_fraction':stats.estimated_savings if stats.activated else 0.0,
            'activated':stats.activated,'compressed_nodes':stats.compressed_nodes,
            'original_nodes':stats.original_nodes,'macro_edges':stats.macro_edges,
            'baseline_expanded':base.expanded,'prism_expanded':r.expanded,
            'expanded_delta':r.expanded-base.expanded,
            'baseline_cost':base.cost,'prism_cost':r.cost,
            'cost_equal':abs(base.cost-r.cost)<1e-9,
            'baseline_time_s':base.elapsed_s,'prism_total_s':total,
            'decision_overhead_s':stats.__dict__.get('estimated_overhead_s',0.0) if False else r.metadata['structural_overhead_s'],
            'compression_ratio':stats.compressed_nodes/max(stats.original_nodes,1),
        })
    activated=[x for x in rows if x['activated']]
    payload={'research_status':'experimental','milestone':'M14','hypothesis':'A lossless, evidence-gated structural representation change can reduce search work without selecting a different search algorithm.','rows':rows,'summary':{
        'n':len(rows),'activation_rate':mean(x['activated'] for x in rows) if rows else 0,
        'mean_expanded_delta':mean(x['expanded_delta'] for x in rows) if rows else 0,
        'mean_expanded_delta_activated':mean(x['expanded_delta'] for x in activated) if activated else 0,
        'mean_time_delta_s':mean(x['prism_total_s']-x['baseline_time_s'] for x in rows) if rows else 0,
        'mean_time_delta_s_activated':mean(x['prism_total_s']-x['baseline_time_s'] for x in activated) if activated else 0,
        'cost_preservation_rate':mean(x['cost_equal'] for x in rows) if rows else 0,
        'mean_compressed_fraction':mean(x['compression_ratio'] for x in activated) if activated else 1,
    },'integrity_note':'The controller uses only structural degree statistics. Baseline outcomes and oracle results are not exposed during decisions. Compression is lossless with respect to path cost because macro-edge costs are exact sums.'}
    p=pathlib.Path(output);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(payload,indent=2)); return payload

if __name__=='__main__':
    p=evaluate(); print(json.dumps(p['summary'],indent=2))

def evaluate_lazy(instances_per_family=20, seed=42, output='results/benchmark_m14_lazy.json'):
    from prism.m14 import LazyStructuralAStar
    insts=[x for x in heterogeneous_suite(instances_per_family,seed) if x.objective=='shortest_path']
    rows=[]
    for i,inst in enumerate(insts):
        base=astar(inst.start,inst.goal,inst.neighbors,inst.h) if inst.heuristic_admissible else dijkstra(inst.start,inst.goal,inst.neighbors,inst.h)
        r=LazyStructuralAStar().run(inst)
        rows.append({'index':i,'instance':inst.name,'baseline_expanded':base.expanded,'lazy_expanded':r.expanded,'expanded_delta':r.expanded-base.expanded,'baseline_time_s':base.elapsed_s,'lazy_time_s':r.elapsed_s,'time_delta_s':r.elapsed_s-base.elapsed_s,'cost_equal':abs(r.cost-base.cost)<1e-9,'junction_count':r.metadata['junction_count']})
    payload={'research_status':'experimental','milestone':'M14b','hypothesis':'Discover structural macro-edges lazily so representation adaptation is paid only for reached regions.','rows':rows,'summary':{'n':len(rows),'mean_expanded_delta':mean(x['expanded_delta'] for x in rows),'mean_time_delta_s':mean(x['time_delta_s'] for x in rows),'cost_preservation_rate':mean(x['cost_equal'] for x in rows)},'integrity_note':'No baseline outcome or oracle value is exposed to the lazy transformer.'}
    pathlib.Path(output).write_text(json.dumps(payload,indent=2)); return payload
