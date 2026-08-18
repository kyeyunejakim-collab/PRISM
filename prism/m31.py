from __future__ import annotations
from dataclasses import dataclass
from time import perf_counter
import heapq
from collections import deque
from typing import Callable, Iterable

@dataclass
class CostProfile:
    policy: str
    found: bool
    cost: float
    expanded: int
    generated: int
    peak_frontier: int
    elapsed_s: float
    neighbor_calls: int
    neighbor_items: int
    heuristic_calls: int
    heap_pushes: int
    heap_pops: int
    queue_pushes: int
    queue_pops: int
    duplicate_checks: int
    duplicate_hits: int
    path_reconstruction_s: float
    estimated_categories_s: dict

class ProfileNeighbors:
    def __init__(self, fn): self.fn=fn; self.calls=0; self.items=0
    def __call__(self,node):
        self.calls += 1
        vals=list(self.fn(node)); self.items += len(vals)
        return vals

def profile_astar(start, goal, neighbors, heuristic):
    pn=ProfileNeighbors(neighbors); hcalls=0; pushes=pops=dups=hits=0; expanded=generated=0; peak=0
    t0=perf_counter(); heap=[(heuristic(start,goal),0,0.0,start)]; hcalls+=1; pushes+=1; g={start:0.0}; parent={}; counter=0
    while heap:
        _,cost,_,node=heapq.heappop(heap); pops+=1
        if cost != g.get(node): continue
        expanded+=1
        if node==goal: break
        for child,w in pn(node):
            dups+=1; nc=cost+w
            if nc < g.get(child,float('inf')):
                if child in g: hits+=1
                g[child]=nc; parent[child]=node; counter+=1
                heapq.heappush(heap,(nc+heuristic(child,goal),nc,counter,child)); pushes+=1; hcalls+=1; generated+=1
        peak=max(peak,len(heap))
    elapsed=perf_counter()-t0
    # Categories are operational proxies, not hardware counters.
    est={'control_heap_s': elapsed*(pops+pushes)/max(1,pops+pushes+pn.items),
         'neighbor_work_s': elapsed*pn.items/max(1,pn.items+pops+pushes),
         'heuristic_s': elapsed*hcalls/max(1,pn.items+pops+pushes),
         'state_management_s': elapsed*dups/max(1,pn.items+pops+pushes)}
    return CostProfile('A*', node==goal, cost if node==goal else float('inf'), expanded, generated, peak, elapsed, pn.calls,pn.items,hcalls,pushes,pops,0,0,dups,hits,0.0,est)

def profile_bfs(start,goal,neighbors):
    pn=ProfileNeighbors(neighbors); pushes=pops=dups=hits=expanded=generated=0; peak=0; t0=perf_counter(); q=deque([start]); pushes=1; seen={start}; found=False
    while q:
        node=q.popleft(); pops+=1; expanded+=1
        if node==goal: found=True; break
        for child,_ in pn(node):
            dups+=1
            if child not in seen: seen.add(child); q.append(child); pushes+=1; generated+=1
            else: hits+=1
        peak=max(peak,len(q))
    elapsed=perf_counter()-t0
    est={'queue_control_s': elapsed*(pops+pushes)/max(1,pops+pushes+pn.items),'neighbor_work_s':elapsed*pn.items/max(1,pn.items+pops+pushes),'state_management_s':elapsed*dups/max(1,pn.items+pops+pushes)}
    return CostProfile('BFS',found,0.0 if found else float('inf'),expanded,generated,peak,elapsed,pn.calls,pn.items,0,0,0,pushes,pops,dups,hits,0.0,est)
