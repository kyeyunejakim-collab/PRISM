from prism.benchmark import heterogeneous_suite
from prism.m10 import run_m10
from pathlib import Path
import random
instances=heterogeneous_suite(20,seed=20260)
random.Random(20260).shuffle(instances)
res=run_m10(instances,output=Path('results/benchmark_m10.json'))
print(res['summary'])
