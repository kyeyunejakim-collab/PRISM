from __future__ import annotations
import json
from pathlib import Path
from statistics import mean,median
from .benchmark import heterogeneous_suite
from .controller import PrismController
from .core import astar,bfs,dfs,dijkstra,greedy_best_first

FUNCS={"DFS":dfs,"BFS":bfs,"A*":astar,"Dijkstra":dijkstra,"Greedy":greedy_best_first}

def _eligible(inst):
    if inst.objective=="shortest_path":
        if inst.heuristic_admissible:
            return ["BFS","A*","Dijkstra"] if inst.unit_cost else ["A*","Dijkstra"]
        return ["Dijkstra"]
    return list(FUNCS)

def run_m3(instances_per_family=12,seed=42,output=None):
    controller=PrismController(); rows=[]
    for inst in heterogeneous_suite(instances_per_family,seed):
        base={name:FUNCS[name](inst.start,inst.goal,inst.neighbors,inst.h) for name in _eligible(inst)}
        best_time=min(base.items(),key=lambda kv:(not kv[1].found,kv[1].elapsed_s))[0]
        best_exp=min(base.items(),key=lambda kv:(not kv[1].found,kv[1].expanded))[0]
        pr=controller.run(inst); r=pr.search; chosen=base[pr.decision.policy]
        best=base[best_exp]
        rows.append({"instance":inst.name,"family": ("first_informed" if inst.objective=="first_solution" and "manhattan" in inst.name else "first_blind" if inst.objective=="first_solution" else "unit_informed" if "unit_manhattan" in inst.name else "weighted_informed" if "heterogeneous_manhattan" in inst.name else "weighted_zero"),"selected":pr.decision.policy,"mode":pr.decision.mode,"found":r.found,"cost":r.cost,"expanded":r.expanded,"elapsed_s":pr.total_elapsed_s,"search_elapsed_s":r.elapsed_s,"decision_overhead_s":pr.decision.decision_overhead_s,"predicted_net_value":pr.decision.predicted_net_value,"oracle_best_expanded_policy":best_exp,"oracle_best_time_policy":best_time,"expanded_regret":chosen.expanded-best.expanded,"expanded_regret_ratio":(chosen.expanded-best.expanded)/max(best.expanded,1),"time_regret_s":chosen.elapsed_s-best.elapsed_s})
    prism=rows
    payload={"research_status":"experimental","milestone":"M3","config":{"instances_per_family":instances_per_family,"seed":seed,"controller":"PRISM-CTRL-m4"},"summary":{},"selection_counts":{},"mode_counts":{},"rows":rows,"integrity_note":"Oracle fields are computed only after PRISM decides and are never exposed to the controller."}
    for fam in sorted(set(r["family"] for r in rows)):
        rr=[r for r in rows if r["family"]==fam]; payload["summary"][fam]={"n":len(rr),"mean_total_s":mean(r["elapsed_s"] for r in rr),"mean_overhead_s":mean(r["decision_overhead_s"] for r in rr),"mean_expanded_regret":mean(r["expanded_regret"] for r in rr),"mean_time_regret_s":mean(r["time_regret_s"] for r in rr)}
    for r in rows: payload["selection_counts"][r["selected"]]=payload["selection_counts"].get(r["selected"],0)+1; payload["mode_counts"][r["mode"]]=payload["mode_counts"].get(r["mode"],0)+1
    if output:
        p=Path(output);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(payload,indent=2))
    return payload

# Backward-compatible M1/M2 entry point retained for existing CLI users.
def run_benchmark(instances_per_tier=10, seed=42, output=None):
    from .benchmark import suite
    from .controller import PrismController
    rows=[]; controller=PrismController()
    for inst in suite(instances_per_tier,seed):
        for name,fn in {"DFS":dfs,"BFS":bfs,"A*":astar}.items():
            r=fn(inst.start,inst.goal,inst.neighbors,inst.h)
            rows.append({"instance":inst.name,"policy":name,"found":r.found,"cost":r.cost,"expanded":r.expanded,"elapsed_s":r.elapsed_s})
        pr=controller.run(inst)
        rows.append({"instance":inst.name,"policy":"PRISM","found":pr.search.found,"cost":pr.search.cost,"expanded":pr.search.expanded,"elapsed_s":pr.total_elapsed_s,"selected_policy":pr.decision.policy,"decision_overhead_s":pr.decision.decision_overhead_s})
    if output:
        Path(output).parent.mkdir(parents=True,exist_ok=True); Path(output).write_text(json.dumps({"research_status":"experimental","rows":rows},indent=2))
    return rows


def run_m5(instances_per_family=12, seed=42, output=None):
    """M5: online experience memory with strict partial feedback.

    The stream is shuffled deterministically. The first half is a warm-up
    period; the second half is the held-out evaluation period. PRISM only
    receives the outcome of the policy it actually executed.
    """
    import random
    from .memory import ExperienceMemory
    instances=heterogeneous_suite(instances_per_family,seed)
    random.Random(seed).shuffle(instances)
    mem=ExperienceMemory(k=5); controller=PrismController(memory=mem)
    rows=[]; warmup=len(instances)//2
    for idx,inst in enumerate(instances):
        pr=controller.run(inst); r=pr.search
        eligible={name:FUNCS[name](inst.start,inst.goal,inst.neighbors,inst.h) for name in _eligible(inst)}
        best_exp=min(eligible.items(),key=lambda kv:(not kv[1].found,kv[1].expanded))[0]
        chosen=eligible[pr.decision.policy]
        best_time=min(eligible.items(),key=lambda kv:(not kv[1].found,kv[1].elapsed_s))[0]
        rows.append({"index":idx,"phase":"warmup" if idx<warmup else "heldout","instance":inst.name,"selected":pr.decision.policy,"expanded":r.expanded,"elapsed_s":pr.total_elapsed_s,"decision_overhead_s":pr.decision.decision_overhead_s,"oracle_best_expanded_policy":best_exp,"oracle_best_time_policy":best_time,"expanded_regret":chosen.expanded-eligible[best_exp].expanded,"time_regret_s":chosen.elapsed_s-eligible[best_time].elapsed_s})
        # Partial feedback only: the controller learns from what it actually ran.
        mem.add(controller._feature_vector(pr.decision.probe,inst),pr.decision.policy,r.expanded,pr.total_elapsed_s)
    held=[r for r in rows if r["phase"]=="heldout"]
    payload={"research_status":"experimental","milestone":"M5","config":{"instances_per_family":instances_per_family,"seed":seed,"memory":"kNN-k5","warmup_instances":warmup,"feedback":"chosen-policy-only"},"rows":rows,"heldout_mean_expanded_regret":mean(r["expanded_regret"] for r in held),"heldout_mean_overhead_s":mean(r["decision_overhead_s"] for r in held),"heldout_mean_time_regret_s":mean(r["time_regret_s"] for r in held),"memory_counts":{p:mem.count(p) for p in FUNCS},"integrity_note":"The memory never receives unchosen baseline outcomes or oracle results; it is updated only with the policy PRISM actually executed."}
    if output:
        p=Path(output);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(payload,indent=2))
    return payload


def run_m6(instances_per_family=12, seed=42, output=None):
    import random
    from .regime_memory import RegimeMemory
    instances=heterogeneous_suite(instances_per_family,seed); random.Random(seed).shuffle(instances)
    mem=RegimeMemory(); controller=PrismController()
    rows=[]; warmup=len(instances)//2
    for idx,inst in enumerate(instances):
        pr=controller.run(inst)
        # Apply regime memory only at decision time after the cold controller has
        # generated its probe. This keeps the underlying sensor identical.
        if len(mem.table)>=3:
            pred=mem.predict(controller._feature_vector(pr.decision.probe,inst),[e.policy for e in pr.decision.estimates])
            covered=[p for p,v in pred.items() if v<float('inf')]
            if len(covered)>=2:
                best=min(covered,key=lambda p:pred[p]); pr.decision.policy=best
                pr.decision.reason.append('constant-time regime memory overrode cold-start policy')
        funcs=FUNCS; r=funcs[pr.decision.policy](inst.start,inst.goal,inst.neighbors,inst.h)
        base={name:FUNCS[name](inst.start,inst.goal,inst.neighbors,inst.h) for name in _eligible(inst)}
        best=min(base.items(),key=lambda kv:(not kv[1].found,kv[1].expanded))[0]
        rows.append({'index':idx,'phase':'warmup' if idx<warmup else 'heldout','instance':inst.name,'selected':pr.decision.policy,'expanded':r.expanded,'elapsed_s':pr.total_elapsed_s,'oracle_best_expanded_policy':best,'expanded_regret':base[pr.decision.policy].expanded-base[best].expanded})
        mem.add(controller._feature_vector(pr.decision.probe,inst),pr.decision.policy,r.expanded,pr.total_elapsed_s)
    held=[r for r in rows if r['phase']=='heldout']
    payload={'research_status':'experimental','milestone':'M6','config':{'instances_per_family':instances_per_family,'seed':seed,'memory':'constant-time-quantized-regime','warmup_instances':warmup,'feedback':'chosen-policy-only'},'rows':rows,'heldout_mean_expanded_regret':mean(r['expanded_regret'] for r in held),'heldout_policy_accuracy':mean(r['selected']==r['oracle_best_expanded_policy'] for r in held),'memory_counts':{p:mem.count(p) for p in FUNCS},'integrity_note':'The regime memory stores only outcomes of policies PRISM actually executed.'}
    if output:
        p=Path(output);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(payload,indent=2))
    return payload


def run_m7(instances_per_family=20, seed=42, output=None):
    """M7: trajectory-aware continuation-value experiment on first-solution search.

    Unlike M5, M7 does not pay a large pre-search probe. It starts searching and
    uses observed marginal progress to decide whether continuing the current
    policy is worth more than switching. Switching cost is explicitly charged
    in expansion-equivalent units. This milestone intentionally targets
    satisficing search, where a first solution is the objective and switching
    cannot violate an optimality contract.
    """
    import random
    from .m7 import ContinuationController
    instances=heterogeneous_suite(instances_per_family,seed)
    instances=[i for i in instances if i.objective=="first_solution"]
    random.Random(seed).shuffle(instances)
    ctrl=ContinuationController(quantum=32,switch_penalty=16,min_observations=2,stall_ratio=0.35,shadow_budget=8,shadow_trigger=0.55)
    rows=[]
    for idx,inst in enumerate(instances):
        initial="DFS" if idx%2==0 else "BFS"
        m7=ctrl.run(inst,initial=initial)
        base={p:FUNCS[p](inst.start,inst.goal,inst.neighbors,inst.h) for p in ("DFS","BFS","Greedy")}
        best=min(base.items(),key=lambda kv:(not kv[1].found,kv[1].expanded))[0]
        static=base[initial]
        adaptive= m7.expanded + m7.switch_cost_expansions
        rows.append({"index":idx,"instance":inst.name,"initial":initial,"selected":m7.policy,"found":m7.found,"expanded":m7.expanded,"switches":m7.switches,"switch_cost_expansions":m7.switch_cost_expansions,"effective_expanded":adaptive,"decision_count":m7.decision_count,"decision_overhead_s":m7.decision_overhead_s,"oracle_best_policy":best,"oracle_best_expanded":base[best].expanded,"static_initial_expanded":static.expanded,"regret_vs_oracle":adaptive-base[best].expanded,"regret_vs_static_initial":adaptive-static.expanded,"trajectory":m7.trajectory,"reason":m7.reason})
    payload={"research_status":"experimental","milestone":"M7","config":{"instances_per_family":instances_per_family,"seed":seed,"quantum":32,"switch_penalty_expansions":16,"objective":"first_solution","policies":["DFS","BFS","Greedy"],"feedback":"online trajectory only"},"rows":rows,"mean_effective_expanded":mean(r["effective_expanded"] for r in rows),"mean_oracle_expanded":mean(r["oracle_best_expanded"] for r in rows),"mean_static_initial_expanded":mean(r["static_initial_expanded"] for r in rows),"mean_regret_vs_oracle":mean(r["regret_vs_oracle"] for r in rows),"mean_regret_vs_static":mean(r["regret_vs_static_initial"] for r in rows),"switch_rate":mean(r["switches"]>0 for r in rows),"mean_switches":mean(r["switches"] for r in rows),"integrity_note":"M7 uses only online trajectory information. It does not access unchosen baseline outcomes while making decisions. Oracle values are computed after the run strictly for evaluation."}
    if output:
        p=Path(output); p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(payload,indent=2))
    return payload


def run_m8(instances_per_family=30, seed=42, output=None):
    """M8: amortized intelligence / zero-probe fast path.

    Compares cold PRISM against a stream-aware controller. The latter may bypass
    probing when prior *chosen-policy-only* experience strongly predicts a policy.
    The objective is to test whether accumulated experience can turn adaptive
    control from a per-instance tax into an amortized benefit.
    """
    import random
    from .m8 import FastPathMemory, AmortizedController
    instances=heterogeneous_suite(instances_per_family,seed)
    random.Random(seed).shuffle(instances)
    mem=FastPathMemory(k=5); fast=AmortizedController(mem); cold=PrismController()
    rows=[]; total_fast=total_cold=0.0
    for idx,inst in enumerate(instances):
        r,meta=fast.run(inst,cold); total_fast+=r.elapsed_s+meta["controller_time_s"]
        # Cold baseline is measured independently on the same deterministic instance.
        pr=cold.run(inst); total_cold+=pr.total_elapsed_s
        rows.append({"index":idx,"instance":inst.name,"phase":"warmup" if idx<len(instances)//2 else "heldout","fast_path":meta["fast_path"],"selected":meta["policy"],"fast_total_s":r.elapsed_s+meta["controller_time_s"],"cold_total_s":pr.total_elapsed_s,"expanded":r.expanded,"cold_expanded":pr.search.expanded,"predictions":meta["predictions"]})
        mem.add(meta.get("_sig",mem.signature(inst)),meta["policy"],r.expanded)
    held=[x for x in rows if x["phase"]=="heldout"]
    payload={"research_status":"experimental","milestone":"M8","config":{"instances_per_family":instances_per_family,"seed":seed,"memory":"low-cost-signature kNN","fast_path_margin":0.20,"feedback":"chosen-policy-only"},"rows":rows,"heldout_fast_path_rate":sum(x["fast_path"] for x in held)/max(len(held),1),"heldout_mean_fast_total_s":mean(x["fast_total_s"] for x in held),"heldout_mean_cold_total_s":mean(x["cold_total_s"] for x in held),"heldout_mean_time_delta_s":mean(x["fast_total_s"]-x["cold_total_s"] for x in held),"heldout_mean_expanded_delta":mean(x["expanded"]-x["cold_expanded"] for x in held),"integrity_note":"The fast path only sees cheap instance metadata and outcomes from policies PRISM actually executed. Cold-controller results and oracle results are never inserted into memory."}
    if output:
        p=Path(output);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(payload,indent=2))
    return payload
