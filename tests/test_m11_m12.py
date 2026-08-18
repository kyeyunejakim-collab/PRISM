from prism.benchmark import heterogeneous_suite
from prism.m11 import CounterfactualBank, VOIController
from prism.m12 import ProgressRace

def test_voi_bank_feature_and_gate_cold_start():
    inst=heterogeneous_suite(instances_per_family=1,seed=11)[0]
    bank=CounterfactualBank(); c=VOIController(bank)
    r,d,t=c.run(inst)
    assert r.found
    assert d['action']=='think'

def test_progress_race_runs_first_solution():
    inst=heterogeneous_suite(instances_per_family=1,seed=12)[-1]
    rr=ProgressRace(max_rounds=2).run(inst)
    assert rr.rounds==2 or rr.found
    assert rr.expansions>0

def test_budgeted_meta_accounts_for_pilots():
    from prism.m13 import BudgetedMetaSearch
    inst=heterogeneous_suite(instances_per_family=1,seed=13)[-1]
    rr=BudgetedMetaSearch(total_budget=128,meta_fraction=.1).run(inst)
    assert rr.meta_expansions>0
    assert rr.expansions>=rr.search_expansions
