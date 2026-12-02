"""amendment 14 (owner 2026-11-30): call endings. KATs are copies of stored GOLD-T2/T4 calls (never edited); no model calls.
(a) cap without the goal action, or no agent closing -> incomplete;  (b) lifecycle_no_ending fires only on real non-endings, hard;
(c) audit checklist items;  the engine gives a planned-drop call that ran to the cap its closing turn."""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src"))
from zen.engine import call_ending as CE  # noqa: E402

K = ROOT / "tests/gate_kats/amendment14"
C = lambda n: json.loads((K / n).read_text())


def test_007_011_cut_at_cap_are_incomplete():
    for n in ("gold-t4_P2001-007.json", "gold-t4_P2001-011.json", "gold-t2_P2001-011.json"):
        d = C(n); iss = CE.ending_issues(d["trace"], d["side"], d["plan"]["archetype"])
        assert any("without an agent closing" in x for x in iss), n
        assert any("create_rsa_request" in x and "turn cap" in x for x in iss), n
        en = CE.ending(d["trace"], d["side"]); assert en["cap_hit"] and en["last_speaker"] == "customer_speech"


def test_planned_drop_without_a_drop_is_not_exempt():
    from zen.engine.tool_integrity import completeness_issues
    d = C("gold-t4_P2001-007.json"); assert d["plan"]["outcome_planned"] == "dropped_or_incomplete"
    assert completeness_issues(d["trace"]["events"], d["plan"], ended_by=CE.ended_by(d["trace"]))     # completeness/3
    assert not CE.real_drop(d["trace"], d["side"])


def test_proper_endings_pass():
    for n in ("gold-t4_P2001-005.json", "gold-t4_P2001-002.json"):      # cap hit, forced closing, goal action done
        d = C(n); assert CE.ending_issues(d["trace"], d["side"], d["plan"]["archetype"]) == [], n
    d = C("gold-t4_P2001-010.json")                                     # closed after the caller's goodbye
    assert CE.ending_issues(d["trace"], d["side"], d["plan"]["archetype"]) == []
    assert CE.goal_status("AUT-ARCH-RESCHEDULE", d["trace"]["events"])["goal_done"] == ["reschedule_appointment"]


def test_cap_with_closing_but_no_goal_is_incomplete():
    d = C("gold-t4_P2001-004.json"); iss = CE.ending_issues(d["trace"], d["side"], d["plan"]["archetype"])
    assert iss == ["the turn cap was hit before the goal action (raise_bill_dispute) or a hand-off"]


def test_lifecycle_no_ending_fires_only_on_real_non_endings():
    from zen.schemas.trace import Trace
    from zen.validation.validators import ValidationReport, check_lifecycle
    def codes(n):
        r = ValidationReport("T"); check_lifecycle(Trace.model_validate(C(n)["trace"]), r)
        return {e.code for e in r.errors}, {w.code for w in r.warnings}
    for n in ("gold-t4_P2001-007.json", "gold-t4_P2001-011.json"):
        e, w = codes(n); assert "lifecycle_no_ending" in e and "lifecycle_no_ending" not in w
    for n in ("gold-t4_P2001-005.json", "gold-t4_P2001-010.json", "gold-t4_P2001-002.json"):
        e, w = codes(n); assert "lifecycle_no_ending" not in e | w, n


def test_ending_gate_and_code_mapping():
    from zen.engine.v2_gates import CODE_GATE
    assert CODE_GATE["lifecycle_no_ending"] == "ending"


def test_audit_checklist_items():
    from zen.engine.audit_gate import ITEMS, VERSION, system_for
    assert VERSION == "audit-gate/8" and {"task_unresolved", "policy_step_skipped"} <= set(ITEMS)
    s = system_for(False); assert "task_unresolved" in s and "location read-back" in s


def test_engine_closing_rule_source():
    src = (ROOT / "src/zen/engine/v3.py").read_text()
    assert 'not (drop_planned and ended_by == "customer")' in src and 'annotations={"hung_up": True' in src and "mark_close()" in src
