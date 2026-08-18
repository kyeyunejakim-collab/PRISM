
from __future__ import annotations
from dataclasses import dataclass
from time import perf_counter
from math import isfinite
import numpy as np
from .benchmark import GraphInstance
from .core import astar
from .m19 import LocalSpeculativeIncumbent

def local_features(inst: GraphInstance) -> np.ndarray:
    """Cheap, proposal-free geometry features.

    These are deliberately computed without running the speculative proposal.
    They summarize local heuristic pressure and branching near the start.
    """
    s,g=inst.start,inst.goal
    ns=list(inst.neighbors(s))
    hs=[inst.h(v,g) for v,_ in ns]
    h0=inst.h(s,g)
    deg=len(ns)
    if hs:
        mn=min(hs); mean=sum(hs)/len(hs); mx=max(hs)
        improving=sum(1 for x in hs if x < h0)
        flat=sum(1 for x in hs if x == h0)
    else:
        mn=mean=mx=h0; improving=flat=0
    # Normalized local pressure. All features are O(degree), no search.
    return np.array([
        1.0,
        h0,
        deg,
        mn,
        mean,
        mx,
        h0-mn,
        improving/max(deg,1),
        flat/max(deg,1),
        (mx-mn),
        deg/max(h0,1.0),
    ], dtype=float)

@dataclass
class M22Model:
    mean: np.ndarray
    scale: np.ndarray
    coef: np.ndarray
    threshold: float
    trained_n: int
    def predict(self, x):
        z=(x-self.mean)/self.scale
        return float(z @ self.coef)
    def should_propose(self, inst):
        if inst.objective!="shortest_path" or not inst.heuristic_admissible or not inst.unit_cost:
            return False, float("-inf")
        x=local_features(inst)
        score=self.predict(x)
        return score>self.threshold, score

def fit_value_model(instances, ridge=10.0):
    """Offline meta-model for predicted expansion savings.

    Training labels are generated from executed exact baselines and M19.
    Deployment never has access to counterfactual/oracle results.
    """
    xs=[]; ys=[]
    prop=LocalSpeculativeIncumbent()
    for inst in instances:
        if inst.objective!="shortest_path" or not inst.heuristic_admissible or not inst.unit_cost:
            continue
        base=astar(inst.start,inst.goal,inst.neighbors,inst.h)
        r,_=prop.run(inst)
        xs.append(local_features(inst)); ys.append(float(base.expanded-r.expanded))
    X=np.vstack(xs); y=np.asarray(ys)
    mean=X.mean(0); scale=X.std(0); scale[scale<1e-9]=1.0
    Z=(X-mean)/scale
    A=Z.T@Z + ridge*np.eye(Z.shape[1])
    coef=np.linalg.solve(A,Z.T@y)
    # Threshold is calibrated on training predictions: only take positive predicted value.
    scores=Z@coef
    threshold=max(0.0, float(np.quantile(scores,0.55)))
    return M22Model(mean,scale,coef,threshold,len(y))

class PredictiveSelectiveIncumbent:
    """M22: selectively buy the M19 proposal only when predicted value is positive."""
    def __init__(self, model:M22Model):
        self.model=model
        self.proposer=LocalSpeculativeIncumbent()
    def run(self, inst:GraphInstance):
        t0=perf_counter()
        take,score=self.model.should_propose(inst)
        if take:
            r,stats=self.proposer.run(inst)
            # proposer already includes its own proposal timing.
            r.metadata.update({"controller":"PRISM-M22","predicted_savings":score,
                               "decision":"SPECULATE"})
            return r, {"take":True,"score":score,"stats":stats}
        r=astar(inst.start,inst.goal,inst.neighbors,inst.h)
        r.metadata.update({"controller":"PRISM-M22","predicted_savings":score,
                           "decision":"ABSTAIN"})
        return r, {"take":False,"score":score,"stats":None}
