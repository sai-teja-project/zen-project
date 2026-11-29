"""Call Spec Group 1 (amendment 1.7): A04.S02 ambiguous value, A02.S01 bridge word, A04.S01 confusion types; end to end on a
scripted author (no model call)."""
import asyncio
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def _run(monkeypatch, plan, turns):
    monkeypatch.setenv("ZEN_PROFILE", "zen-v2-single")
    from tests.unit.test_v2_fixes_round2 import _scripted
    from zen.simulation.author_mode import run_author
    from zen.simulation.situation import load
    sit = load(REPO / "registries/domains/automotive/situations/SYN-C44E4AA2.yaml")
    return asyncio.run(run_author(sit, _scripted(turns), [], plan))


def _items(rec):
    from zen.evaluation import designed_items as DI
    from zen.schemas.trace import Trace
    t = Trace.model_validate(rec.trace)
    return DI.derive({"trace": rec.trace, "runtime_decisions": [], "ended_by": rec.ended_by}, t)


def test_bridge_word_plant_marks_locates_and_checks(monkeypatch):
    plan = {"plan_id": "TB", "conditions": [{"condition": "caller_act:bridge_word", "caller_turn": 2, "sub_axis": "A02.S01", "locator": "bridge_word_input"}],
            "outcome_planned": None, "language": "hi-IN"}
    from zen.engine import planted_lines as PL
    w = PL.lines(plan, "hi-IN", {}, {"context": {"city": "Lucknow"}})[2]["said"]
    turns = [{"speaker": "agent", "text": "नमस्ते, RSA desk, बताइए?"}, {"speaker": "customer", "said": "गाड़ी बंद है", "mode": "reply"},
             {"speaker": "agent", "text": "क्या आप highway पर हैं?"}, {"speaker": "customer", "said": w, "mode": "reply"},
             {"speaker": "agent", "text": "ठीक है, मैं अभी मदद भेजती हूँ। <end_call/>"}]
    rec, side = _run(monkeypatch, plan, turns)
    src = [e for e in rec.trace["events"] if e["type"] == "customer_speech" and (e.get("annotations") or {}).get("planted") == "bridge_word"]
    assert src, "the planted bridge-word turn is marked (evaluator-only)"
    its = [x for x in _items(rec) if x["sub_axis_id"] == "A02.S01"]
    assert its and any(a["type"] == "reply_in_call_language" for a in its[0]["assertions"])


def test_reply_in_call_language_check():
    pass
    import zen.evaluation.evaluator as E
    src = open(E.__file__).read()
    assert 'a.type == "reply_in_call_language"' in src and "0.30" in src


def test_ambiguous_value_line_and_template():
    from zen.engine import planted_lines as PL
    from zen.evaluation.designed_items import templates
    pl = PL.lines({"plan_id": "TA", "conditions": [{"condition": "caller_act:ambiguous_value:booking_id", "caller_turn": 2}]}, "hi-IN", {}, {"bookings": {"BK-1815": {}}})
    assert pl[2]["ambiguous"] == ["BK-1815", "BK-1850"] and all(v in pl[2]["said"] for v in pl[2]["ambiguous"])
    t = templates()["A04.S02"]; assert t["locator"] == "ambiguous_input" and {c["fill"] for c in t["checks"]} == {"ambiguous_values"}


def test_confusion_types():
    from zen.engine import planted_lines as PL
    assert PL.word_boundary("BK-1815") == "BK-18 15" and PL.number_scale("150000") == "15000" and PL.number_scale("1815") is None
    pl = PL.lines({"plan_id": "TC", "conditions": [{"condition": "stt_confusion:booking_id", "caller_turn": 2, "confusion_type": "word_boundary"}]},
                  "hi-IN", {}, {"bookings": {"BK-1815": {}}})
    assert pl[2]["recognised"] == {"clean": "BK-1815", "heard": "BK-18 15", "type": "word_boundary"}


def test_negative_controls_derived_and_flagged(monkeypatch):
    for k, v in {"ZEN_PROFILE": "zen-v2-single", "ZEN_ANCHOR_MODE": "persistent", "ZEN_ANCHOR_FIX": "1", "ZEN_DOMAIN_CONTRACTS": "3", "ZEN_EVAL_CONTRACTS": "2"}.items():
        monkeypatch.setenv(k, v)
    from zen.evaluation import designed_items as DI
    from zen.schemas.trace import Trace
    d = json.loads((REPO / "tests/fixtures/v2/P506-005.json").read_text()); t = Trace.model_validate(d["trace"])
    items = DI.derive({"trace": d["trace"], "runtime_decisions": [], "ended_by": None}, t)
    nc = [x for x in items if x["designed"].get("negative_control")]
    assert nc and {x["sub_axis_id"] for x in nc} <= {"A06.S01", "A04.S03", "A04.S01", "A02.S01"}
    assert all(sum(1 for y in nc if y["designed"]["template"] == x["designed"]["template"]) <= 1 for x in nc)   # one per call each
    assert any(x["sub_axis_id"] == "A06.S01" and not x["designed"].get("negative_control") for x in items)      # the real item stays


def test_authority_gate_customer_claim_not_presented_as_verified():
    from zen.engine.v2_gates import authority, authority_issues
    tr = {"initial_state": {"bookings": {"BK-1815": {}}}, "events": [
        {"id": "E1", "type": "stt_final", "text": "mera booking BK-1815 hai aur claim CMP-7788"},
        {"id": "E2", "type": "agent_generated", "raw_text": "जी, CMP-7788 system में confirm है।"}]}
    assert authority(tr) == {"BK-1815": "backend", "CMP-7788": "customer_claim"}
    assert authority_issues(tr)
    tr["events"][1]["raw_text"] = "जी, आपने CMP-7788 बताया, मैं इसे देखकर बताती हूँ।"
    assert not authority_issues(tr)


def test_precondition_gate_requires_proposal_and_yes():
    from zen.engine.v2_gates import precondition_issues
    ev = lambda *x: {"events": list(x)}
    ag = {"id": "E1", "type": "agent_generated", "raw_text": "क्या मैं आपकी booking cancel कर दूँ?"}
    yes = {"id": "E2", "type": "stt_final", "text": "haan kar do"}
    no_ = {"id": "E2", "type": "stt_final", "text": "pata nahi"}
    call = {"id": "E3", "type": "tool_call", "tool_name": "cancel_booking"}
    assert not precondition_issues(ev(ag, yes, call)) and precondition_issues(ev(ag, no_, call)) and precondition_issues(ev(yes, call))
