from __future__ import annotations
from dataclasses import dataclass
from collections import defaultdict
from math import log1p

@dataclass
class RegimeStats:
    count:int=0
    mean_expanded:float=0.0
    mean_elapsed_s:float=0.0
    def update(self,expanded:float,elapsed_s:float):
        self.count+=1; a=1.0/self.count
        self.mean_expanded += a*(expanded-self.mean_expanded)
        self.mean_elapsed_s += a*(elapsed_s-self.mean_elapsed_s)

class RegimeMemory:
    """Constant-time, transparent experience memory based on quantized regimes.

    The goal is to test whether expensive nearest-neighbour reasoning can be
    replaced by a tiny state signature without sacrificing predictive value.
    Only executed-policy feedback is stored.
    """
    def __init__(self): self.table=defaultdict(dict)
    @staticmethod
    def signature(features):
        b,front,depth,dup,minw,maxw,hstart,obj,unit,adm=features
        return (round(log1p(max(b,0)),1), min(8,int(float(front)).bit_length() if front>=1 else 0), min(8,int(float(depth)).bit_length() if depth>=1 else 0), round(dup,1), round(minw,0), round(maxw,0), round(log1p(max(hstart,0)),1), int(obj), int(unit), int(adm))
    def add(self,features,policy,expanded,elapsed_s):
        sig=self.signature(features)
        if policy not in self.table[sig]: self.table[sig][policy]=RegimeStats()
        self.table[sig][policy].update(expanded,elapsed_s)
    def predict(self,features,policies):
        stats=self.table.get(self.signature(features),{})
        return {p:(stats[p].mean_expanded if p in stats else float('inf')) for p in policies}
    def count(self,policy): return sum(v.count for cell in self.table.values() for p,v in cell.items() if p==policy)
