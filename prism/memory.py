from __future__ import annotations
from dataclasses import dataclass
from math import sqrt
from typing import Iterable

@dataclass
class Experience:
    features: tuple[float, ...]
    policy: str
    expanded: float
    elapsed_s: float

class ExperienceMemory:
    """Transparent online k-nearest-neighbour experience memory.

    Only outcomes of policies actually executed by PRISM are stored. No oracle
    baseline outcome is inserted. This makes the memory a partial-feedback
    online learner rather than an offline VBS disguised as a model.
    """
    def __init__(self, k: int = 5):
        self.k=max(1,k); self.rows:list[Experience]=[]

    @staticmethod
    def _distance(a: tuple[float,...], b: tuple[float,...]) -> float:
        return sqrt(sum((x-y)**2 for x,y in zip(a,b)))

    def add(self, features: Iterable[float], policy: str, expanded: float, elapsed_s: float) -> None:
        self.rows.append(Experience(tuple(features),policy,float(expanded),float(elapsed_s)))

    def predict(self, features: Iterable[float], policies: Iterable[str]) -> dict[str,float]:
        q=tuple(features); out={p:float('inf') for p in policies}
        for p in policies:
            neighbours=sorted(((self._distance(q,r.features),idx,r) for idx,r in enumerate(self.rows) if r.policy==p), key=lambda x:x[0])[:self.k]
            if not neighbours: continue
            weights=[1.0/(d+1e-6) for d,_,_ in neighbours]
            out[p]=sum(w*r.expanded for w,(_,_,r) in zip(weights,neighbours))/sum(weights)
        return out

    def count(self, policy: str) -> int:
        return sum(r.policy==policy for r in self.rows)
