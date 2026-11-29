import glob, json, os
import pytest
from zen.evaluation import golden as G
from zen.schemas.trace import Trace
from zen.checkpoints.extract import decision_boundaries

F = sorted(glob.glob("tests/fixtures/integrity/*.json"))


@pytest.fixture
def case():
    r = json.load(open(F[0])); r = r if "trace" in r else {"trace": r}
    t = Trace.model_validate(r["trace"]); ev = t.events
    i = next(i for i in decision_boundaries(t) if ev[i].type == "tool_result")
    return t, r, ev[i]


def cp(b, **k): return {"boundary": b, "sub_axes": ["A05.S05"], "critical": ["A05.S05"], "acceptable": ["state the result"], "forbidden": ["invent"], "verdict": "ok", **k}


def test_good_kept_and_bad_dropped(case):
    t, r, e = case
    assert G.check(t, r, cp(e.id), []) == []
    assert G.check(t, r, cp("E999"), [])
    assert G.check(t, r, cp(e.id, acceptable=["quote 98765431"]), [])
    assert G.check(t, r, cp(e.id, faults=[{"event": e.id, "id": "F1"}]), [])
    assert G.check(t, r, cp(e.id, tool_facts=[{"event": e.id, "field": "nope_field", "value": "1"}]), [])
    k, v = next((k, v) for k, v in e.result.items() if isinstance(v, (int, str)))
    assert not G.check(t, r, cp(e.id, tool_facts=[{"event": e.id, "field": k, "value": str(v)}]), [])


def test_clean_removes_always_on_and_noncritical_flags(case):
    t, r, e = case
    g = G.clean(t, r, {"checkpoints": [cp(e.id, sub_axes=["A05.S04", "A02.S03"], critical=["A05.S04"]), cp(e.id)]}, [])
    assert g["checkpoints"][0]["sub_axes"] == ["A05.S04"] and g["checkpoints"][0]["critical"] == [] and len(g["dropped"]) == 1


def test_emi_schema_lists_the_tenures():
    from zen.registries.domain import load_tools
    assert load_tools("automotive")["get_emi_quote"].parameters["tenure_months"].enum == [36, 48, 60, 72, 84]


def test_prompt_never_contains_the_owner_file():
    assert "R01" not in G.system_prompt() and "Faizabad" not in G.system_prompt()


def test_unmentioned_decisions_are_reported(case):
    t, r, e = case
    g = G.clean(t, r, {"checkpoints": [cp(e.id)], "skipped": []}, [])
    assert e.id not in g["unmentioned"] and len(g["unmentioned"]) == len(decision_boundaries(t)) - 1


def test_four_part_sum_and_wrong_sum():
    m = {1892000, 287000, 25000, 300000}
    assert G._derivable("1280000", set(), m) and not G._derivable("1281000", set(), m)
