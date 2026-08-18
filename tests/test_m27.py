import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from prism.benchmark import _grid
from prism.m23 import fit_path_affinity
from prism.m27 import estimate_rent_or_buy

def test_m27_exact_decision_measurement():
    train=[_grid(12,12,.1,100+i,'unit','manhattan') for i in range(4)]
    model=fit_path_affinity(train)
    inst=_grid(18,18,.15,500,'unit','manhattan')
    d=estimate_rent_or_buy(inst,model,20)
    assert d.action in {'rent','buy'}
    assert d.estimated_break_even >= 0 or d.estimated_break_even == float('inf')
