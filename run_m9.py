from prism.benchmark import heterogeneous_suite, suite
from prism.m9 import run_m9
from pathlib import Path

# Mixed scale stream: easy instances plus larger, denser instances. The point is
# to search for the regime in which conditional intelligence can repay itself.
small=suite(8,seed=900)
large=heterogeneous_suite(8,seed=1200)
instances=small+large
p=Path('results/benchmark_m9.json')
p.parent.mkdir(exist_ok=True)
res=run_m9(instances,output=p)
print(res['summary'])
