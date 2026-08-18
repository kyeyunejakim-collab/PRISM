from __future__ import annotations
from dataclasses import dataclass
from time import perf_counter
import heapq
from .benchmark import GraphInstance
from .core import SearchResult, astar, dijkstra
from .m14 import _corridor_maps

@dataclass
class GateStats:
    scanned_nodes:int=0
    activated_nodes:int=0
    bypassed_nodes:int=0
    estimated_chain_steps:int=0

class MorphologyGatedAStar:
    """M16: pay-as-you-go structural macro expansion.

    PRISM does not preprocess the graph and does not always contract a reached
    corridor. At each expanded junction it cheaply inspects only the local
    corridor. A macro-edge is materialized only when the local morphology
    predicts that skipping the corridor will remove enough intermediate
    expansions to justify the scan.

    Exactness invariant: macro edges are sums of original edge weights along
    an existing corridor; no pruning occurs. This is an experimental mechanism,
    not a novelty claim.
    """
    def __init__(self, min_chain:int=4, min_skip:int=2):
        self.min_chain=min_chain
        self.min_skip=min_skip

    def _macro_neighbors(self, u, out, und, junction, stats):
        result=[]
        for v,w0 in out.get(u,[]):
            stats.scanned_nodes += 1
            cost=w0; prev=u; cur=v; chain=0; seen={(u,v)}
            while cur not in junction:
                chain += 1; stats.estimated_chain_steps += 1
                nxts=und.get(cur,set())-{prev}
                if len(nxts)!=1: break
                nxt=next(iter(nxts))
                ws=[w for x,w in out.get(cur,[]) if x==nxt]
                if not ws: break
                cost += ws[0]; prev,cur=cur,nxt
                if (prev,cur) in seen: break
                seen.add((prev,cur))
            if cur in junction and chain >= self.min_chain:
                result.append((cur,cost,chain))
            else:
                result.append((v,w0,0))
        return result

    def run(self, inst:GraphInstance):
        if inst.objective != 'shortest_path':
            return astar(inst.start,inst.goal,inst.neighbors,inst.h), GateStats(), 0.0
        if not inst.heuristic_admissible:
            return dijkstra(inst.start,inst.goal,inst.neighbors), GateStats(), 0.0
        t0=perf_counter(); out,und=_corridor_maps(inst)
        junction={n for n in inst.adjacency if len(und.get(n,set()))!=2} | {inst.start,inst.goal}
        stats=GateStats(); cache={}
        heap=[(inst.h(inst.start,inst.goal),0,inst.start)]
        g={inst.start:0.0}; parent={}; counter=0; generated=1; expanded=0; peak=1
        while heap:
            f,_,u=heapq.heappop(heap)
            gu=g.get(u)
            if gu is None or abs(f-(gu+inst.h(u,inst.goal)))>1e-12: continue
            expanded += 1
            if u==inst.goal:
                path=[]; cur=u
                while cur!=inst.start: path.append(cur); cur=parent[cur]
                path.append(inst.start); path.reverse()
                return SearchResult(True,path,gu,generated,expanded,peak,perf_counter()-t0,0,{'policy':'PRISM-M16','controller':'morphology_gate','gate':stats.__dict__}),stats,perf_counter()-t0
            # Only junctions can benefit from a corridor jump.
            if u in cache:
                choices=cache[u]
            elif u in junction:
                raw=self._macro_neighbors(u,out,und,junction,stats)
                # Activate only if at least one sufficiently long corridor is found.
                if any(chain >= self.min_chain for _,_,chain in raw):
                    stats.activated_nodes += 1
                    choices=tuple((v,w) for v,w,chain in raw)
                else:
                    stats.bypassed_nodes += 1
                    choices=tuple(out.get(u,()))
                cache[u]=choices
            else:
                choices=tuple(out.get(u,()))
            for v,w in choices:
                ng=gu+w
                if ng < g.get(v,float('inf')):
                    g[v]=ng; parent[v]=u; counter+=1
                    heapq.heappush(heap,(ng+inst.h(v,inst.goal),counter,v)); generated+=1
            peak=max(peak,len(heap))
        return SearchResult(False,[],float('inf'),generated,expanded,peak,perf_counter()-t0,0,{'policy':'PRISM-M16','controller':'morphology_gate','gate':stats.__dict__}),stats,perf_counter()-t0
