from pathlib import Path
import csv
p=Path(__file__).resolve().parents[1]/'results_m32_native.csv'
rows=list(csv.DictReader(p.open()))
assert len(rows)==160
assert {r['algorithm'] for r in rows}=={'BFS','ASTAR'}
assert all(float(r['ms'])>=0 for r in rows)
assert all(int(r['expanded'])>0 for r in rows)
# Every benchmark configuration has exactly one BFS and one A* run.
keys={}
for r in rows:
    k=(r['n'],r['p'],r['seed'])
    keys.setdefault(k,set()).add(r['algorithm'])
assert len(keys)==80
assert all(v=={'BFS','ASTAR'} for v in keys.values())
print('M32 tests: PASS')
