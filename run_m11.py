from pathlib import Path
from prism.benchmark import heterogeneous_suite
from prism.m11 import evaluate

if __name__=='__main__':
    root=Path(__file__).parent
    instances=heterogeneous_suite(instances_per_family=10,seed=700)
    out=root/'results'/'benchmark_m11.json'
    payload=evaluate(instances,train_fraction=0.5,output=out)
    print(payload['summary'])
