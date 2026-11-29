"""Opportunity contracts cover every authoritative sub-axis; levers are real circumstances; planner uses them."""
import random, yaml
from zen.evaluation.contracts import contracts, levers
from zen.registries.taxonomy import load_taxonomy


def test_every_subaxis_has_a_contract_and_levers_exist():
    c = contracts(); ids = {s.id for s in load_taxonomy().sub_axes()}
    causal = set(yaml.safe_load(open("registries/knowledge/causal_realization.yaml"))["circumstances"])
    missing = [s for s in ids if s not in c and not s.startswith(("A03.S0", "A05."))]
    assert not missing, missing
    assert all(l in causal for k in c for l in levers(k)), "lever not in causal map"
    assert c["A10.S01"]["status"] == "unsupported"


def test_planner_uses_circumstance_lever_for_undercovered_turn_dynamics(tmp_path):
    from zen.engine.ledger import RunLedger
    from zen.engine.planner import plan_round
    from zen.engine.spec import DatasetSpec
    spec = DatasetSpec.model_validate(dict(name="t", scenarios=["AUT-ARCH-RSA-EXPIRED"], languages={"hi-IN": 1.0},
        mode_shares={"naturalistic": 1.0}, evaluation=[{"sub_axis": "A02.S02", "min_validated": 1}],
        budget={"max_tokens": 10**9}, exploration=0.0))
    picks = plan_round(spec, RunLedger(tmp_path / "l.json"), 2, random.Random(0))
    assert any(p.get("circumstance") in levers("A02.S02") for p in picks)
