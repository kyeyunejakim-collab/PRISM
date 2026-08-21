"""Controlled paired revalidation of M33.

This benchmark preserves the historical M33 result and separately tests it under:
- identical frozen instances
- randomized method order
- warm-up
- repeated trials
- explicit controller-inclusive timing
- canonical A* after removal of per-expansion O(depth) telemetry overhead
- the exact incumbent verifier with an infinite incumbent as an implementation-matched reference

It intentionally records raw observations so aggregate claims can be recomputed.
"""
from __future__ import annotations
import argparse, gc, json, random, statistics, time
from prism.benchmark import _grid
from prism.core import astar
from prism.m17 import exact_astar_with_incumbent
from prism.m33 import SelfFinancingIncumbent

CTRL = SelfFinancingIncumbent()

def run(inst, method):
    if method == "astar":
        return astar(inst.start, inst.goal, inst.neighbors, inst.h)
    if method == "fair_verifier":
        return exact_astar_with_incumbent(inst, float("inf"))[0]
    return CTRL.run(inst)[0]

def pct(a, b):
    return (a / b - 1.0) * 100.0 if b else 0.0

def summary(rows, a, b):
    vals = [pct(r[a], r[b]) for r in rows if r[b] > 0]
    if not vals:
        return None
    return {
        "mean_pct": statistics.mean(vals),
        "median_pct": statistics.median(vals),
        "stdev_pct": statistics.stdev(vals) if len(vals) > 1 else 0.0,
        "n": len(vals),
    }

def run_suite(p, instances, repeats, seed, order_seed):
    frozen = [_grid(100, 100, p, seed + i, "unit", "manhattan") for i in range(instances)]
    warm = _grid(30, 30, p, seed + 999999, "unit", "manhattan")
    for method in ("astar", "fair_verifier", "m33"):
        run(warm, method)

    rng = random.Random(order_seed)
    rows = []
    for rep in range(repeats):
        for i, inst in enumerate(frozen):
            order = ["astar", "fair_verifier", "m33"]
            rng.shuffle(order)
            gc.disable()
            ext, results = {}, {}
            for method in order:
                t0 = time.perf_counter()
                results[method] = run(inst, method)
                ext[method] = time.perf_counter() - t0
            gc.enable()
            m = results["m33"]
            meta = m.metadata
            activated = meta.get("proposal_cost", float("inf")) < float("inf")
            rows.append({
                "rep": rep,
                "instance": i,
                "order": order,
                "activated": activated,
                "astar_external_s": ext["astar"],
                "fair_external_s": ext["fair_verifier"],
                "m33_external_s": ext["m33"],
                "astar_internal_s": results["astar"].elapsed_s,
                "fair_internal_s": results["fair_verifier"].elapsed_s,
                "m33_internal_s": results["m33"].elapsed_s,
                "astar_expanded": results["astar"].expanded,
                "fair_expanded": results["fair_verifier"].expanded,
                "m33_expanded": results["m33"].expanded,
                "astar_cost": results["astar"].cost,
                "fair_cost": results["fair_verifier"].cost,
                "m33_cost": results["m33"].cost,
                "proposal_ms": meta.get("proposal_time_s", 0.0) * 1000.0,
            })
    activated = [r for r in rows if r["activated"]]
    abstained = [r for r in rows if not r["activated"]]
    return {
        "n_instances": instances,
        "repeats": repeats,
        "n_runs": len(rows),
        "activation_rate": len(activated) / len(rows),
        "cost_mismatch_vs_astar": sum(r["m33_cost"] != r["astar_cost"] for r in rows),
        "cost_mismatch_vs_fair": sum(r["m33_cost"] != r["fair_cost"] for r in rows),
        "m33_vs_astar_external": summary(rows, "m33_external_s", "astar_external_s"),
        "m33_vs_fair_external": summary(rows, "m33_external_s", "fair_external_s"),
        "m33_vs_fair_internal": summary(rows, "m33_internal_s", "fair_internal_s"),
        "m33_vs_fair_expansions": summary(rows, "m33_expanded", "fair_expanded"),
        "astar_vs_fair_external": summary(rows, "astar_external_s", "fair_external_s"),
        "activated_m33_vs_fair_external": summary(activated, "m33_external_s", "fair_external_s"),
        "abstained_m33_vs_fair_external": summary(abstained, "m33_external_s", "fair_external_s"),
        "raw": rows,
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--instances", type=int, default=10)
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--seed", type=int, default=200000)
    ap.add_argument("--order-seed", type=int, default=20260818)
    ap.add_argument("--p", type=float, nargs="+", default=[0.02, 0.05, 0.15, 0.25])
    ap.add_argument("--output", default="results_m33_controlled.json")
    args = ap.parse_args()
    result = {
        "methodology": {
            "paired_instances": True,
            "randomized_order": True,
            "warmup": True,
            "repeats": args.repeats,
            "controller_overhead_included": True,
            "historical_results_preserved": True,
            "canonical_astar_depth_telemetry_fixed": True,
            "fair_verifier_reference": "exact_astar_with_incumbent(inf)",
        },
        "suites": {},
    }
    for p in args.p:
        result["suites"][f"p{p:.2f}"] = run_suite(p, args.instances, args.repeats, args.seed + int(p * 1000), args.order_seed + int(p * 1000))
    with open(args.output, "w") as f:
        json.dump(result, f, indent=2)
    print(json.dumps({k: {m: v for m, v in s.items() if m != "raw"} for k, s in result["suites"].items()}, indent=2))

if __name__ == "__main__":
    main()
