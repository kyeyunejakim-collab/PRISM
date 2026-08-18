from __future__ import annotations
from dataclasses import dataclass
from statistics import mean
from time import perf_counter
from .m14 import corridor_compress
from .core import astar,dijkstra

@dataclass
class ArmStats:
    n:int=0
    mean_cost:float=0.0
    mean_expanded:float=0.0
    def update(self,cost,expanded):
        self.n+=1
        self.mean_cost += (cost-self.mean_cost)/self.n
        self.mean_expanded += (expanded-self.mean_expanded)/self.n

class StructuralBandit:
    """M15: contextual, chosen-action-only learning for representation choice.

    Arms are ORIGINAL and COMPRESSED. The controller observes only the outcome
    of the arm it actually ran. An epsilon exploration probability is used until
    enough evidence exists. This is deliberately a research baseline, not a
    novelty claim.
    """
    def __init__(self, epsilon=0.15, min_samples=2):
        self.epsilon=epsilon; self.min_samples=min_samples
        self.buckets={}

    def _bucket(self,inst):
        # Structural context only: graph size and two-neighbor corridor fraction.
        out,und=self._maps(inst)
        n=len(und); frac=sum(len(v)==2 for v in und.values())/max(n,1)
        size=0 if n<500 else 1 if n<1500 else 2 if n<5000 else 3
        corr=0 if frac<.15 else 1 if frac<.30 else 2
        return (size,corr)

    @staticmethod
    def _maps(inst):
        out={n:list(inst.neighbors(n)) for n in inst.adjacency}; und={n:set() for n in inst.adjacency}
        for u,edges in out.items():
            for v,_ in edges: und[u].add(v); und.setdefault(v,set()).add(u)
        return out,und

    def _arms(self,b):
        return self.buckets.setdefault(b,{'original':ArmStats(),'compressed':ArmStats()})

    def choose(self,inst):
        import random
        b=self._bucket(inst); arms=self._arms(b)
        if arms['original'].n<self.min_samples or arms['compressed'].n<self.min_samples:
            return 'compressed' if arms['compressed'].n < arms['original'].n else 'original',b,'explore'
        if random.Random(hash((b,arms['original'].n,arms['compressed'].n))).random()<self.epsilon:
            return random.Random(hash((b,'eps',arms['original'].n))).choice(['original','compressed']),b,'explore'
        return ('compressed' if arms['compressed'].mean_cost < arms['original'].mean_cost else 'original'),b,'exploit'

    def run(self,inst):
        t0=perf_counter(); action,b,mode=self.choose(inst)
        if action=='compressed': c,stats=corridor_compress(inst)
        else: c=inst; stats=None
        fn=astar if inst.heuristic_admissible else dijkstra
        r=fn(c.start,c.goal,c.neighbors,c.h); total=perf_counter()-t0
        self._arms(b)[action].update(total,r.expanded)
        r.metadata.update({'controller':'PRISM-REP-M15','action':action,'bucket':b,'mode':mode,'decision_overhead_s':0.0,'compression':stats.__dict__ if stats else None})
        return r,total,action,b,mode
