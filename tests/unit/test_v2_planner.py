"""FINAL PLAN A4: v2 planner + coverage ledger."""
import collections
from zen.engine.ledger import V2Ledger
from zen.engine.planner import met, plan_v2, v2_deficits, v2_targets
from zen.evaluation.tiers import tiers

EMPTY = {"items": {}, "calls": {}}


def test_deterministic_and_well_formed():
    a, b = plan_v2(EMPTY, {}, 30, 7), plan_v2(EMPTY, {}, 30, 7)
    assert a == b
    T = v2_targets(); scope = set(tiers()["validated"]) | set(tiers()["provisional"])
    for p in a:
        assert p["language"] in T["languages"] and p["direction"] in ("inbound", "outbound")
        cs = p["conditions"]; turns = [c["caller_turn"] for c in cs]
        assert len(cs) <= T["planting"]["max_conditions_per_call"]
        assert all(b - a >= T["planting"]["min_turn_gap"] for a, b in zip(turns, turns[1:]))      # >= 2 turns apart
        assert len({c["sub_axis"] for c in cs}) == len(cs) and len(set(turns)) == len(turns)     # one target per boundary
        assert {c["sub_axis"] for c in cs} <= scope and all(c["condition"] != "none" for c in cs)


def test_languages_and_outcomes_balanced():
    ps = plan_v2(EMPTY, {}, 40, 3)
    lang = collections.Counter(p["language"] for p in ps)
    assert abs(lang["hi-IN"] - lang["ta-IN"]) <= 2
    for p in ps:                                                                                    # decision 4
        assert (p["mode"] == "diagnostic") == bool(p["conditions"]) and ((p["outcome_planned"] is None) == bool(p["conditions"]))


def test_naturalistic_calls_follow_production_mix():
    T = v2_targets(); scope = sorted(set(tiers()["validated"]) | set(tiers()["provisional"]))
    full = {"items": {s: {l: 60 for l in T["languages"]} for s in scope}, "calls": {}}            # nothing to plant: all naturalistic
    out = collections.Counter(p["outcome_planned"] for p in plan_v2(full, {}, 40, 3))
    assert out["dropped_or_incomplete"] > out["completed_in_call"] and None not in out


def test_stops_at_target(tmp_path):
    T = v2_targets(); scope = sorted(set(tiers()["validated"]) | set(tiers()["provisional"]))
    full = {"items": {s: {l: 60 for l in T["languages"]} for s in scope}, "calls": {}}
    assert met(full, scope) == set(scope) and not v2_deficits(full, scope)
    assert all(not p["conditions"] for p in plan_v2(full, {}, 5, 1))
    part = {"items": {"A06.S01": {"hi-IN": 60, "ta-IN": 60}}, "calls": {}}
    assert not any(c["sub_axis"] == "A06.S01" for p in plan_v2(part, {}, 20, 1) for c in p["conditions"])


def test_ledger_counts_at_most_two_items_per_call(tmp_path):
    L = V2Ledger(tmp_path / "l.json")
    L.add({"trace_id": "T1", "language": "hi-IN", "items": [{"sub_axis": "A05.S05", "boundary": f"E{k}"} for k in range(4)], "outcome": "completed_in_call"})
    L.add({"trace_id": "T2", "language": "ta-IN", "items": [{"sub_axis": "A05.S05", "boundary": "E1"}]})
    L.reject("P1", "opening", ["x"]); L.save()
    c = V2Ledger(tmp_path / "l.json").coverage()
    assert c["items"]["A05.S05"] == {"hi-IN": 2, "ta-IN": 1} and c["calls"]["A05.S05"] == 2
    assert V2Ledger(tmp_path / "l.json").gate_rejections() == {"opening": 1}
