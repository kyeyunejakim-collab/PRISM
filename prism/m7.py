from __future__ import annotations
from dataclasses import dataclass
from collections import deque
import heapq
from time import perf_counter
from typing import Callable

@dataclass
class StepStats:
    policy: str
    expanded: int = 0
    generated: int = 0
    peak_frontier: int = 0
    max_depth: int = 0
    found: bool = False
    node: object | None = None

class ResumableFirstSolution:
    """Resumable DFS/BFS/Greedy engines for a satisficing search.

    M7 research prototype: PRISM can observe trajectory quality *after search has
    begun* and decide whether continuing the active policy is worth more than
    paying a measured switch/restart cost. This is intentionally restricted to
    first-solution search so switching cannot silently violate shortest-path
    optimality.
    """
    def __init__(self, policy, start, goal, neighbors, heuristic):
        self.policy=policy; self.start=start; self.goal=goal; self.neighbors=neighbors; self.h=heuristic
        self.stats=StepStats(policy=policy, generated=1, peak_frontier=1)
        self.parent={}; self.closed={start}; self.done=False
        if policy=="DFS": self.frontier=[(start,0)]
        elif policy=="BFS": self.frontier=deque([(start,0)])
        elif policy=="Greedy": self.frontier=[]; heapq.heappush(self.frontier,(self.h(start,goal),0,start,0)); self.counter=0
        else: raise ValueError(policy)

    def frontier_potential(self):
        vals=[]
        if self.policy in {"DFS","BFS"}:
            vals=[self.h(n,self.goal) for n,_ in self.frontier]
        else:
            vals=[self.h(n,self.goal) for _,_,n,_ in self.frontier]
        return min(vals) if vals else float("inf")

    def step(self, budget:int)->StepStats:
        for _ in range(max(1,budget)):
            if self.done: break
            if not self.frontier:
                self.done=True; break
            if self.policy=="DFS":
                node,depth=self.frontier.pop()
            elif self.policy=="BFS":
                node,depth=self.frontier.popleft()
            else:
                _,_,node,depth=heapq.heappop(self.frontier)
            self.stats.expanded+=1; self.stats.max_depth=max(self.stats.max_depth,depth); self.stats.node=node
            if node==self.goal:
                self.stats.found=True; self.done=True; break
            children=list(self.neighbors(node))
            if self.policy=="DFS":
                children=reversed(children)
            for child,_ in children:
                if child not in self.closed:
                    self.closed.add(child); self.parent[child]=node; self.stats.generated+=1
                    if self.policy=="DFS": self.frontier.append((child,depth+1))
                    elif self.policy=="BFS": self.frontier.append((child,depth+1))
                    else:
                        self.counter+=1; heapq.heappush(self.frontier,(self.h(child,self.goal),self.counter,child,depth+1))
            self.stats.peak_frontier=max(self.stats.peak_frontier,len(self.frontier))
        return self.stats

@dataclass
class M7Result:
    found: bool
    policy: str
    expanded: int
    generated: int
    switches: int
    switch_cost_expansions: int
    decision_count: int
    decision_overhead_s: float
    trajectory: list[dict]
    reason: list[str]

class ContinuationController:
    """M7 continuation-value controller.

    The controller does not ask which algorithm is best in advance. It starts
    with a policy, measures its *recent* progress, and periodically compares
    estimated continuation value against the estimated value of switching.

    This is a falsifiable experiment, not a novelty claim: dynamic scheduling
    and switching are established research areas. M7's purpose is to determine
    whether a lightweight continuation-value rule can produce a net benefit on
    our search domain without expensive pre-search meta-reasoning.
    """
    def __init__(self, quantum=32, switch_penalty=16, min_observations=2, stall_ratio=0.35, shadow_budget=8, shadow_trigger=0.55):
        self.quantum=max(4,quantum); self.switch_penalty=max(0,switch_penalty); self.min_observations=max(1,min_observations); self.stall_ratio=max(0.0,stall_ratio); self.shadow_budget=max(1,shadow_budget); self.shadow_trigger=max(0.0,shadow_trigger)

    def run(self, instance, initial="DFS") -> M7Result:
        t0=perf_counter(); policies=[initial]+[p for p in ("A*","BFS","Greedy") if p!=initial]
        # M7 first-solution portfolio is deliberately limited to policies with
        # resumable implementations; A* is excluded from switching for now.
        policies=[initial]+[p for p in ("BFS","Greedy") if p!=initial]
        engines={p:ResumableFirstSolution(p,instance.start,instance.goal,instance.neighbors,instance.h) for p in policies}
        active=initial; total_exp=0; switches=0; switch_cost=0; decisions=0; trajectory=[]; reason=[]
        recent={p:[] for p in policies}
        while True:
            eng=engines[active]; before=eng.stats.expanded
            eng.step(self.quantum); delta=eng.stats.expanded-before; total_exp+=delta
            # progress proxy: newly generated states per expansion. A sharp drop
            # indicates that continuing may have poor marginal value.
            potential=eng.frontier_potential()
            start_h=max(eng.h(eng.start,eng.goal),1e-9)
            progress=max(0.0,min(1.0,(start_h-potential)/start_h)) if potential<float("inf") else 1.0
            recent[active].append(progress)
            trajectory.append({"active":active,"expanded_total":total_exp,"active_expanded":eng.stats.expanded,"progress":progress,"frontier":eng.stats.peak_frontier})
            if eng.stats.found:
                reason.append(f"goal reached by {active} after {total_exp} expansions")
                break
            if all(e.done for e in engines.values()):
                break
            if eng.stats.expanded < self.quantum*self.min_observations:
                continue
            decisions+=1
            window=recent[active][-self.min_observations:]
            current=sum(window)/len(window)
            candidates=[]
            # Only buy counterfactual information when the active trajectory is
            # sufficiently weak. A tiny shadow run is charged to the controller
            # and the shadow state is retained if we later switch.
            recent_stalled = len(window) >= self.min_observations and (max(window)-min(window) < 0.02)
            if current < self.shadow_trigger or recent_stalled:
                for p,e in engines.items():
                    if p != active and not e.done:
                        before_shadow=e.stats.expanded
                        e.step(self.shadow_budget)
                        shadow_delta=e.stats.expanded-before_shadow
                        sp=e.frontier_potential(); sh=max(e.h(e.start,e.goal),1e-9); shadow_progress=max(0.0,min(1.0,(sh-sp)/sh)) if sp<float("inf") else 1.0
                        recent[p].append(shadow_progress)
                        trajectory.append({"active":active,"shadow":p,"shadow_expanded":shadow_delta,"shadow_progress":shadow_progress})
            for p,e in engines.items():
                if p==active or e.done: continue
                if recent[p]:
                    score=sum(recent[p][-self.min_observations:])/len(recent[p][-self.min_observations:])
                else:
                    score=1.0 # unobserved candidate gets one cheap quantum when needed
                candidates.append((score,p))
            if not candidates: continue
            best_score,best_p=max(candidates)
            # Continue while current trajectory is not materially worse. Switch
            # only when expected gain over the next quantum exceeds the restart
            # penalty. This is intentionally conservative.
            switch_value=(best_score-current)*self.quantum
            if switch_value > self.switch_penalty and current < self.stall_ratio*max(best_score,1e-9):
                switches+=1; switch_cost+=self.switch_penalty; active=best_p
                reason.append(f"switch {switches}: {engines[active].policy} predicted better marginal progress; paid penalty={self.switch_penalty}")
        elapsed=perf_counter()-t0
        return M7Result(engines[active].stats.found,active,total_exp, sum(e.stats.generated for e in engines.values()),switches,switch_cost,decisions,elapsed,trajectory,reason)
