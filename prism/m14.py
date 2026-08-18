from __future__ import annotations
from dataclasses import dataclass
from time import perf_counter
from typing import Iterable

from .core import SearchResult, astar, bfs, dijkstra
from .benchmark import GraphInstance

@dataclass
class CompressionStats:
    activated: bool
    original_nodes: int
    compressed_nodes: int
    macro_edges: int
    estimated_savings: float
    reason: str


def _corridor_maps(inst: GraphInstance):
    out={n:list(inst.neighbors(n)) for n in inst.adjacency}
    und={n:set() for n in inst.adjacency}
    for u,edges in out.items():
        for v,_ in edges:
            und.setdefault(v,set()).add(u); und[u].add(v)
    return out,und


def corridor_compress(inst: GraphInstance, min_chain: int = 3):
    """Losslessly contract maximal two-neighbor corridors in a graph.

    The benchmark graphs are represented with directed adjacency entries even
    when the topology is undirected. We therefore identify corridor structure
    from the undirected topology but preserve every directed edge weight when
    constructing each macro edge. No baseline outcome is consulted.
    """
    out, und=_corridor_maps(inst)
    junctions={n for n in inst.adjacency if len(und.get(n,set()))!=2} | {inst.start,inst.goal}
    if len(junctions)>=len(inst.adjacency):
        return inst, CompressionStats(False,len(inst.adjacency),len(inst.adjacency),0,0.0,'no two-neighbor corridors')
    new_adj={n:[] for n in junctions}; macros=0; compressed_nodes=0
    for u in junctions:
        for v,w0 in out.get(u,[]):
            path_cost=w0; prev=u; cur=v; chain_len=0; seen_local={(u,v)}
            while cur not in junctions:
                chain_len+=1
                nxts=und.get(cur,set())-{prev}
                if len(nxts)!=1: break
                nxt=next(iter(nxts))
                directed=[w for x,w in out.get(cur,[]) if x==nxt]
                if not directed: break
                path_cost+=directed[0]; prev,cur=cur,nxt
                if (prev,cur) in seen_local: break
                seen_local.add((prev,cur))
            if cur in junctions:
                new_adj[u].append((cur,path_cost)); macros+=1; compressed_nodes+=chain_len
    if compressed_nodes<min_chain:
        return inst, CompressionStats(False,len(inst.adjacency),len(inst.adjacency),macros,0.0,'insufficient compressible corridor')
    h={n:inst.h(n,inst.goal) for n in junctions}
    compressed=GraphInstance(inst.name+'__macro',{n:tuple(v) for n,v in new_adj.items()},inst.start,inst.goal,h,inst.objective,inst.heuristic_admissible,inst.unit_cost,inst.domain+'_macro')
    savings=compressed_nodes/max(len(inst.adjacency),1)
    return compressed, CompressionStats(True,len(inst.adjacency),len(junctions),macros,savings,'two-neighbor corridor compression')


class StructuralPRISM:
    """M14: evidence-gated lossless search-space representation change.

    Unlike earlier milestones, PRISM does not choose among search algorithms.
    It decides whether the representation itself should change. The decision is
    made only from the graph's local structural statistics, before execution.
    """
    def __init__(self,min_chain=3):
        self.min_chain=min_chain

    def decide(self, inst):
        t0=perf_counter(); _, und=_corridor_maps(inst)
        n=len(und); corridors=sum(1 for node in und if len(und[node])==2)
        frac=corridors/max(n,1)
        # Require a meaningful corridor population. This threshold is a
        # hypothesis, not a benchmark-derived oracle.
        activate=frac >= 0.20
        return activate, frac, perf_counter()-t0

    def run(self, inst):
        t0=perf_counter(); activate, frac, overhead=self.decide(inst)
        if activate:
            c,stats=corridor_compress(inst,self.min_chain)
        else:
            c=inst; stats=CompressionStats(False,len(inst.adjacency),len(inst.adjacency),0,0.0,"low corridor density")
        if inst.objective=="shortest_path":
            fn=astar if inst.heuristic_admissible else dijkstra
        else:
            fn=astar if inst.heuristic_admissible else bfs
        r=fn(c.start,c.goal,c.neighbors,c.h)
        r.metadata.update({"controller":"PRISM-SS-M14","structural_overhead_s":overhead,"corridor_fraction":frac,"compression":stats.__dict__})
        return r,stats,perf_counter()-t0

class LazyStructuralAStar:
    """M14b: discover structural macro-edges only when a search reaches them."""
    def __init__(self):
        self.cache={}
    def run(self, inst: GraphInstance):
        import heapq
        t0=perf_counter(); out,und=_corridor_maps(inst)
        junction={n for n in inst.adjacency if len(und.get(n,set()))!=2} | {inst.start,inst.goal}
        self.cache={}; counter=0; heap=[(inst.h(inst.start,inst.goal),0,inst.start)]; g={inst.start:0.0}; parent={}; expanded=0; generated=1
        while heap:
            f,_,u=heapq.heappop(heap); gu=g.get(u)
            if gu is None or abs(f-(gu+inst.h(u,inst.goal)))>1e-12: continue
            expanded+=1
            if u==inst.goal:
                path=[]; cur=u
                while cur!=inst.start: path.append(cur); cur=parent[cur]
                path.append(inst.start); path.reverse()
                return SearchResult(True,path,gu,generated,expanded,len(heap),perf_counter()-t0,0,{'policy':'LazyStructuralA*','controller':'PRISM-SS-M14b','junction_count':len(junction),'topology_scan_nodes':len(und)})
            if u not in self.cache:
                macros=[]
                for v,w0 in out.get(u,[]):
                    cost=w0; prev=u; cur=v; seen={(u,v)}
                    while cur not in junction:
                        nxts=und.get(cur,set())-{prev}
                        if len(nxts)!=1: break
                        nxt=next(iter(nxts)); ws=[w for x,w in out.get(cur,[]) if x==nxt]
                        if not ws: break
                        cost+=ws[0]; prev,cur=cur,nxt
                        if (prev,cur) in seen: break
                        seen.add((prev,cur))
                    macros.append((cur,cost))
                self.cache[u]=tuple(macros)
            for v,w in self.cache[u]:
                ng=gu+w
                if ng<g.get(v,float('inf')):
                    g[v]=ng; parent[v]=u; counter+=1; heapq.heappush(heap,(ng+inst.h(v,inst.goal),counter,v)); generated+=1
        return SearchResult(False,[],float('inf'),generated,expanded,len(heap),perf_counter()-t0,0,{'policy':'LazyStructuralA*','controller':'PRISM-SS-M14b','junction_count':len(junction),'topology_scan_nodes':len(und)})
