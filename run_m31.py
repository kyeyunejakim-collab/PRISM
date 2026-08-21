import json, statistics
from prism.benchmark import grid_instance
from prism.m31 import profile_astar, profile_bfs

def run():
    rows=[]
    configs=[(50,50,.05),(50,50,.25),(100,100,.05),(100,100,.25),(150,150,.20)]
    for w,h,p in configs:
        for seed in range(5):
            inst=grid_instance(w,h,p,10000+seed)
            a=profile_astar(inst.start,inst.goal,inst.neighbors,inst.h)
            b=profile_bfs(inst.start,inst.goal,inst.neighbors)
            for r in (a,b):
                rows.append({'size':f'{w}x{h}','p':p,'seed':seed,'policy':r.policy,'elapsed_s':r.elapsed_s,'expanded':r.expanded,'generated':r.generated,'neighbor_items':r.neighbor_items,'heuristic_calls':r.heuristic_calls,'heap_or_queue_ops':r.heap_pushes+r.heap_pops+r.queue_pushes+r.queue_pops,'duplicate_checks':r.duplicate_checks,'duplicate_hits':r.duplicate_hits,'estimated_categories_s':r.estimated_categories_s})
    with open('results_m31.json','w') as f: json.dump(rows,f,indent=2)
    print('M31 completed:',len(rows),'profiles')
    for policy in ('A*','BFS'):
        x=[r for r in rows if r['policy']==policy]
        print(policy,'mean ms',statistics.mean(r['elapsed_s'] for r in x)*1000,'mean expanded',statistics.mean(r['expanded'] for r in x),'mean neighbor items',statistics.mean(r['neighbor_items'] for r in x))
if __name__=='__main__': run()
