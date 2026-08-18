from __future__ import annotations

import argparse
from .benchmark import grid_instance
from .controller import PrismController
from .core import astar, bfs, dfs
from .experiments import run_benchmark


def main() -> None:
    parser = argparse.ArgumentParser(prog="prism")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("smoke")
    b = sub.add_parser("benchmark")
    b.add_argument("--instances", type=int, default=10)
    b.add_argument("--seed", type=int, default=42)
    b.add_argument("--output", default="results/benchmark.json")
    t = sub.add_parser("test")
    args = parser.parse_args()
    if args.command == "smoke":
        inst = grid_instance(12, 12, 0.15, 42)
        prism = PrismController().run(inst)
        print(f"PRISM selected {prism.decision.policy} (confidence={prism.decision.confidence:.2f})")
        print(f"found={prism.search.found} cost={prism.search.cost} expanded={prism.search.expanded} total={prism.total_elapsed_s:.6f}s")
    elif args.command == "benchmark":
        records = run_benchmark(args.instances, args.seed, args.output)
        print(f"wrote {len(records)} records to {args.output}")
    elif args.command == "test":
        import pytest
        raise SystemExit(pytest.main(["-q"]))

if __name__ == "__main__":
    main()
