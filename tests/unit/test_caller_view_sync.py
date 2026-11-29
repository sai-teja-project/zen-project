"""caller-view-sync/1 (GOLD-T1b item 0): for every archetype (hi-IN and ta-IN, several stored situations each) the caller's view equals
the sandbox the agent's tools read, on vehicle model + registration, booking / appointment / job-card ids, city and branch, customer
name, amounts and dates; and the pre-flight finds no mismatch."""
import importlib.util
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src"))
_ENV = dict(os.environ)                     # importing v2_run sets ZEN_PROFILE + profile env for the process: restore it
_spec = importlib.util.spec_from_file_location("v2_run_cvs", ROOT / "scripts/v2_run.py"); V2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(V2)
os.environ.clear(); os.environ.update(_ENV)


def _archetypes():
    from zen.simulation.situation import load, situations_dir
    return sorted({load(f, fill=False).archetype for f in situations_dir().glob("*.yaml")})


CASES = [(a, lang, k) for a in _archetypes() for lang in ("hi-IN", "ta-IN") for k in range(3)]


@pytest.mark.parametrize("arch,lang,k", CASES)
def test_caller_view_equals_sandbox(arch, lang, k):
    from zen.engine import caller_sync as CS
    from zen.engine.v3 import prepare_world
    plan = {"plan_id": f"PCVS-{k:03d}", "archetype": arch, "language": lang, "conditions": []}
    sit = V2.mock_situation(plan)
    if sit is None:
        pytest.skip("no stored situation")
    world, maps = prepare_world(plan, sit)
    st = world.initial_state; view = CS.synced_view(sit, world, maps); r = view["your_records"]
    assert CS.mismatches(view, st, sit, orig=world._orig_state) == []
    _, cust = CS._holder(st); ctx = st.get("context") or {}
    if "account_holder_name" in r:                                   # third party: only the holder's name
        assert r["account_holder_name"] == cust.get("name"); return
    assert r.get("your_name_on_the_account") == cust.get("name")
    assert r.get("city") == ctx.get("city") and r.get("dealer_branch") == ctx.get("dealer")
    for v in r.get("your_vehicles") or []:                           # vehicle model and registration
        assert v["registration"] in st["vehicles"] and v["model"] == st["vehicles"][v["registration"]]["model"]
    for coll in ("bookings", "appointments", "job_cards", "complaints", "bills"):   # ids, amounts, dates
        for row in r.get(coll) or []:
            rec = st[coll][row["id"]]
            for key, val in row.items():
                if key != "id": assert rec[key] == val, (coll, key)
