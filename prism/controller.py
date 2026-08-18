from __future__ import annotations
from dataclasses import asdict, dataclass
from time import perf_counter
from typing import Literal
from .benchmark import GraphInstance
from .core import SearchResult, astar, bfs, dfs, dijkstra, greedy_best_first, pilot_search
from .memory import ExperienceMemory

Policy = Literal["DFS","BFS","A*","Dijkstra","Greedy"]

@dataclass
class ProbeEvidence:
    elapsed_s: float; generated:int; expanded:int; peak_frontier:int; depth:int
    branching_estimate:float; frontier_growth:float; duplicate_rate:float; graph_seen:int
    probe_budget:int; probe_mode:str; min_edge:float; max_edge:float; mean_edge:float; heuristic_start:float

@dataclass
class PolicyEstimate:
    policy:Policy; expected_work:float; expected_memory:float; expected_overhead:float; utility:float

@dataclass
class Decision:
    policy:Policy; confidence:float; reason:list[str]; probe:ProbeEvidence
    estimates:list[PolicyEstimate]; decision_overhead_s:float; skipped_rich_probe:bool
    mode:str; predicted_net_value:float

@dataclass
class PrismResult:
    search:SearchResult; decision:Decision; total_elapsed_s:float

class PrismController:
    """M3 controller: net-value gating + objective-aware portfolio selection.

    The controller is deliberately conservative. It may choose to *not* perform
    expensive meta-reasoning when a single policy is strongly indicated. On
    uncertain heterogeneous cases it can purchase a richer probe. This is an
    experimental scheduling hypothesis, not a novelty claim.
    """
    def __init__(self, probe_budget=96, rich_probe_budget=256, rich_threshold=0.12, meta_cost_fraction=0.06, pilot_budget=24, memory: ExperienceMemory | None = None):
        self.probe_budget=max(16,probe_budget); self.rich_probe_budget=max(self.probe_budget,rich_probe_budget)
        self.rich_threshold=rich_threshold; self.meta_cost_fraction=meta_cost_fraction; self.pilot_budget=max(4,pilot_budget); self.memory=memory

    def _probe(self, instance, budget):
        t0=perf_counter(); stack=[(instance.start,0)]; seen={instance.start}; generated=1; expanded=0; peak=1; depth=0
        child_total=dup=edges=0; samples=[]; weights=[]
        while stack and expanded<budget:
            node,d=stack.pop(); expanded+=1; depth=max(depth,d); children=list(instance.neighbors(node)); child_total+=len(children); edges+=len(children)
            for child,w in children:
                weights.append(w)
                if child in seen: dup+=1
                else: seen.add(child); stack.append((child,d+1)); generated+=1
            peak=max(peak,len(stack)); samples.append(len(stack))
        first=samples[0] if samples else 0; last=samples[-1] if samples else 0
        return ProbeEvidence(perf_counter()-t0,generated,expanded,peak,depth,child_total/max(expanded,1),(last-first)/max(abs(first),1),dup/max(edges,1),len(seen),budget,"structural-stack",min(weights or [1.0]),max(weights or [1.0]),sum(weights)/max(len(weights),1),instance.h(instance.start,instance.goal))

    def _eligible(self, instance):
        if instance.objective=="shortest_path":
            if instance.heuristic_admissible:
                return ["BFS","A*","Dijkstra"] if instance.unit_cost else ["A*","Dijkstra"]
            # Without an admissible heuristic, only uniform-cost search is a
            # guaranteed optimal baseline in this prototype.
            return ["Dijkstra"]
        return ["DFS","BFS","A*","Dijkstra","Greedy"]

    def _estimate(self,p,instance):
        b=max(p.branching_estimate,1); width=max(p.peak_frontier,1); depth=max(p.depth,1); dup=min(max(p.duplicate_rate,0),.8)
        weighted=not instance.unit_cost or p.max_edge>1.0
        hstrength=p.heuristic_start/max((abs(instance.start-instance.goal)+1),1)  # only a coarse signal; never treated as ground truth
        scores={
            "DFS": depth*(1+.18*b)+.1*width,
            "BFS": width*(1+.5*b)+3*max(p.frontier_growth,0)+2,
            "Dijkstra": width*(1+.32*b)+4*(p.max_edge-p.min_edge),
            "A*": .42*width+2.2*b+1.2*depth-1.5*min(hstrength,4),
            "Greedy": .28*width+1.5*b+0.5*depth-2*min(hstrength,4),
        }
        mem={"DFS":depth,"BFS":width,"Dijkstra":width,"A*":.65*width,"Greedy":.45*width}
        estimates=[]
        for pol in self._eligible(instance):
            work=max(.01,scores[pol]); utility=1/(work+.012*mem[pol]+1e-9)
            estimates.append(PolicyEstimate(pol,work,mem[pol],0,utility))
        return estimates

    @staticmethod
    def _margin(es):
        o=sorted(es,key=lambda x:x.utility,reverse=True); return 1.0 if len(o)<2 else (o[0].utility-o[1].utility)/max(o[0].utility,1e-12)

    @staticmethod
    def _feature_vector(probe: ProbeEvidence, instance: GraphInstance) -> tuple[float, ...]:
        return (float(probe.branching_estimate), float(probe.peak_frontier), float(probe.depth), float(probe.duplicate_rate), float(probe.min_edge), float(probe.max_edge), float(probe.heuristic_start), float(instance.objective=="shortest_path"), float(instance.unit_cost), float(instance.heuristic_admissible))

    def decide(self,instance):
        t0=perf_counter(); probe=self._probe(instance,self.probe_budget); est=self._estimate(probe,instance); margin=self._margin(est)
        memory_predictions={}
        if self.memory is not None and len(self.memory.rows) >= 8:
            policies=[e.policy for e in est]
            memory_predictions=self.memory.predict(self._feature_vector(probe,instance), policies)
            # Memory is advisory: only replace the heuristic score when it has
            # evidence for at least two competing policies. Otherwise cold-start
            # behavior remains unchanged.
            covered=[p for p in policies if memory_predictions.get(p,float('inf'))<float('inf')]
            if len(covered)>=2:
                for e in est:
                    pred=memory_predictions.get(e.policy,float('inf'))
                    if pred<float('inf'):
                        e.expected_work=pred
                        e.utility=1.0/(pred+0.012*e.expected_memory+1e-9)
                margin=self._margin(est)
        pilot_results=[]
        # When the controller is uncertain, observe a small amount of *actual*
        # progress from the top two policies. This is a restart-cost experiment:
        # the pilot is deliberately charged to PRISM's intelligence budget.
        if len(est) > 1 and (margin < max(self.rich_threshold, 0.18) or instance.objective=="first_solution"):
            top=[e.policy for e in sorted(est,key=lambda x:x.utility,reverse=True)[:(len(est) if instance.objective=="first_solution" else 2)]]
            pilot_results=[pilot_search(pol,instance.start,instance.goal,instance.neighbors,instance.h,self.pilot_budget) for pol in top]
            if pilot_results:
                # Prefer the policy that reached the goal in the pilot; otherwise
                # use observed expansion productivity as a tie-break signal.
                solved=[x for x in pilot_results if x["found"]]
                if solved:
                    chosen=solved[0]["policy"]
                elif instance.objective=="first_solution":
                    # For satisficing search, early depth reached is a direct
                    # proxy for progress toward a first solution; generated
                    # volume alone can reward a wide but unproductive search.
                    chosen=max(pilot_results,key=lambda x:(x.get("max_depth",0), x["progress"]))["policy"]
                else:
                    chosen=max(pilot_results,key=lambda x:(x["progress"], -x["peak_frontier"]))["policy"]
                for e in est:
                    if e.policy==chosen: e.utility*=1.12
                margin=self._margin(est)
        rich=False
        if margin<self.rich_threshold:
            probe=self._probe(instance,self.rich_probe_budget); est=self._estimate(probe,instance); margin=self._margin(est); rich=True
        est.sort(key=lambda x:x.utility,reverse=True); best=est[0]
        # Net-value gate: if the predicted benefit over the second-best is too small,
        # prefer the best-supported baseline rather than spending more meta-computation.
        controller_cost=perf_counter()-t0
        # Convert controller time into an approximate equivalent number of
        # expansions using the observed probe throughput. This makes the
        # meta-cost comparable to the search-work metric rather than mixing
        # incomparable units (a bug in M2/M3 early drafts).
        expansions_per_second=probe.expanded/max(probe.elapsed_s,1e-9)
        meta_expansion_cost=controller_cost*expansions_per_second
        best_work=best.expected_work
        second_work=est[1].expected_work if len(est)>1 else best_work
        expected_savings=max(0.0, second_work-best_work)
        predicted_net_value=expected_savings-meta_expansion_cost
        mode="adaptive-select"
        reasons=[f"branching≈{probe.branching_estimate:.2f}",f"frontier={probe.peak_frontier}",f"edge-weight range={probe.min_edge:.1f}..{probe.max_edge:.1f}",f"decision margin={margin:.1%}"]
        if rich: reasons.append("uncertainty triggered a richer probe")
        else: reasons.append("cheap probe was sufficient")
        if pilot_results:
            reasons.append("uncertainty also triggered a bounded progress pilot")
        if memory_predictions:
            reasons.append("online experience memory supplied prior policy-cost estimates")
        if predicted_net_value<0:
            mode="conservative-baseline"
            # This is deliberately explicit: when meta-reasoning predicts a negative return,
            # PRISM refuses to pretend adaptation is valuable. Choose the best utility baseline.
            reasons.append("predicted meta-value is negative; PRISM declines extra adaptation cost")
        else:
            reasons.append("predicted meta-value is positive enough to justify adaptation")
        return Decision(best.policy,min(.99,max(.3,.5+margin)),reasons,probe,est,controller_cost,not rich,mode,predicted_net_value)

    def run(self,instance):
        t0=perf_counter(); d=self.decide(instance); funcs={"DFS":dfs,"BFS":bfs,"A*":astar,"Dijkstra":dijkstra,"Greedy":greedy_best_first}
        r=funcs[d.policy](instance.start,instance.goal,instance.neighbors,instance.h)
        r.metadata.update({"controller":"PRISM-CTRL-m4","decision_overhead_s":d.decision_overhead_s,"probe_elapsed_s":d.probe.elapsed_s,"confidence":d.confidence,"mode":d.mode,"predicted_net_value":d.predicted_net_value,"decision_estimates":[asdict(e) for e in d.estimates],"memory_enabled":self.memory is not None})
        return PrismResult(r,d,perf_counter()-t0)
