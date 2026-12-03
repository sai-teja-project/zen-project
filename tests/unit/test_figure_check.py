"""figure-check/1 (owner 2026-12-03, item 2): caller figures vs sandbox, derived figures included; derived-figure remap in caller-view-sync."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src"))
from zen.engine import figure_check as FC, caller_sync as CS

ORIG = {"context": {"now": "2026-11-16T13:00:00+05:30"}, "bookings": {"BK-1": {"amount_paid": 25000, "cancellation_deduction": 2500, "balance_due": 0}}}
NEW = {"context": {"now": "2026-11-16T13:00:00+05:30"}, "bookings": {"BK-7918": {"amount_paid": 33750, "cancellation_deduction": 3375, "balance_due": 0}}}


def view(rule):
    return {"decision_rules": [rule], "beliefs": [], "knows": ["She paid Rs 33,750"], "history": [], "objectives": []}


def test_stale_derived_refund_is_a_violation_and_a_correct_one_is_not():
    bad = FC.violations(view("accepts if the refund amount is Rs 22,500"), NEW)
    assert [v["figure"] for v in bad] == [22500] and bad[0]["role"] == "record"
    assert FC.violations(view("accepts if the refund amount is Rs 30,375"), NEW) == []          # paid - deduction is derived, allowed
    assert FC.violations(view("objects to a Rs 3,375 deduction"), NEW) == []                        # stored number


def test_planted_misconception_is_exempt_but_untagged_belief_is_not():
    tagged = {**view("x"), "beliefs": [{"text": "the refund is Rs 40,000", "true_in_world": False}]}
    assert FC.violations(tagged, NEW) == []
    untagged = {**view("x"), "beliefs": [{"text": "the refund amount is Rs 40,000", "true_in_world": None}]}
    assert [v["figure"] for v in FC.violations(untagged, NEW)] == [40000]


def test_derived_map_follows_the_base_amounts():
    dm = CS.derived_map(ORIG, NEW)
    assert dm.get("22500") == "30375"
    t = CS.apply_map("accepts if the refund is Rs 22,500", dm)
    assert "30,375" in t or "30375" in t
    assert CS.derived_map(ORIG, ORIG) == {}                                                         # nothing changed, nothing to map


def test_state_without_money_records_is_unverifiable_not_a_violation_role():
    sales = {"context": {"now": "2026-11-16"}, "vehicles": {"V1": {"model": "Creta"}}}
    v = FC.violations({"objectives": ["get Rs 2,00,000 for the old car in exchange, quotation amount"], "decision_rules": [], "beliefs": [], "knows": [], "history": []}, sales)
    assert v and all(x["role"] == "caller_or_tool" for x in v)


def test_blocking_list_and_third_party_quote_is_not_a_record_violation():
    v = {"decision_rules": ["accepts if the refund amount is Rs 22,500"], "beliefs": [{"text": "a nearby shop quoted him roughly Rs 5,000 for the charge", "true_in_world": None}], "knows": [], "history": [], "objectives": []}
    b = FC.blocking(v, NEW)
    assert len(b) == 1 and "22500" in b[0] and "decision_rules" in b[0]
