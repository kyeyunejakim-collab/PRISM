from pathlib import Path
from prism.benchmark import heterogeneous_suite
from prism.m12 import evaluate
if __name__=='__main__':
 root=Path(__file__).parent
 p=evaluate(heterogeneous_suite(instances_per_family=10,seed=900),root/'results'/'benchmark_m12.json')
 print(p['summary'])
