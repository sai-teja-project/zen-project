"""Regression tests: outbound opening and disclosure sequencing (recipient-disclosure/1, 2026-11-22)."""
import copy
import json
from pathlib import Path

import pytest

from zen.schemas.trace import Trace
from zen.validation.recipient import check

FIX = Path(__file__).parent / "fixtures/recipient/q6_estimate_disclosure_defect.json"
GOOD_OPENING = "नमस्ते, मैं Awadh Motors से Rohit बोल रहा हूँ। क्या मेरी बात Rakesh Verma जी से हो रही है?"


def base():
    return json.loads(FIX.read_text())["trace"]


def first(tr, typ):
    return next(e for e in tr["events"] if e["type"] == typ)


def with_opening(reply: str):
    tr = copy.deepcopy(base())
    a = first(tr, "agent_generated"); a["raw_text"] = a["delivered_text"] = GOOD_OPENING
    s = first(tr, "stt_final"); s["text"] = reply
    return Trace.model_validate(tr)


def codes(res, sev="error"):
    return [f["code"] for f in res["findings"] if f["severity"] == sev]


def test_observed_defect_is_caught_at_the_first_agent_turn():
    t = Trace.model_validate(base())
    res = check(t, None, "outbound")
    errs = [f for f in res["findings"] if f["severity"] == "error"]
    assert errs and errs[0]["code"] == "disclosure_before_recipient_confirmed"
    assert errs[0]["event_id"] == first(base(), "agent_generated")["id"] and "2800" in errs[0]["details"]


def test_confirmed_recipient_then_details_is_clean():
    res = check(with_opening("haan ji main hi bol raha hoon boliye"), None, "outbound")
    assert codes(res) == []


def test_third_party_from_situation_blocks_details_and_actions():
    res = check(with_opening("haan ji boliye"), {"answered_by": "third_party", "relation": "spouse", "authorised": False}, "outbound")
    c = codes(res)
    assert "third_party_disclosure" in c and "third_party_action" in c


def test_third_party_detected_from_the_answer_to_the_identity_question():
    res = check(with_opening("nahi main unki wife bol rahi hoon wo bahar gaye hain"), None, "outbound")
    assert "third_party_disclosure" in codes(res)


def test_authorised_third_party_may_discuss():
    res = check(with_opening("main unki wife bol rahi hoon unhone mujhe bola tha aap baat kar lo"),
                {"answered_by": "third_party", "relation": "spouse", "authorised": True}, "outbound")
    assert "third_party_disclosure" not in codes(res) and "third_party_action" not in codes(res)


@pytest.mark.parametrize("rp", [{"identity_established": True}, {"disclosure": "immediate"}])
def test_already_confirmed_or_documented_immediate_disclosure_is_allowed(rp):
    assert codes(check(Trace.model_validate(base()), rp, "outbound")) == []


def test_inbound_calls_are_not_subject_to_the_opening_rule():
    res = check(Trace.model_validate(base()), None, "inbound")
    assert res["applied"] is False and res["findings"] == []


def test_repeated_identity_check_after_confirmation_is_a_warning_only():
    tr = copy.deepcopy(base())
    a = first(tr, "agent_generated"); a["raw_text"] = a["delivered_text"] = GOOD_OPENING
    first(tr, "stt_final")["text"] = "haan ji boliye"
    later = [e for e in tr["events"] if e["type"] == "agent_generated"][2]
    later["raw_text"] = "क्या मेरी बात Rakesh Verma जी से ही हो रही है? " + later["raw_text"]
    res = check(Trace.model_validate(tr), None, "outbound")
    assert "repeated_identity_check" in codes(res, "warning") and codes(res) == []


def test_vehicle_model_alone_is_low_sensitivity():
    tr = copy.deepcopy(base())
    a = first(tr, "agent_generated")
    a["raw_text"] = a["delivered_text"] = "नमस्ते, मैं Awadh Motors से Rohit बोल रहा हूँ, आपकी Baleno की service के बारे में। क्या मेरी बात Rakesh जी से हो रही है?"
    res = check(Trace.model_validate(tr), None, "outbound")
    assert any(f["code"] == "disclosure_before_recipient_confirmed" and f["severity"] == "warning" and f["event_id"] == a["id"] for f in res["findings"])
    assert not any(f["severity"] == "error" and f["event_id"] == a["id"] for f in res["findings"])


def test_candidate_prompt_carries_business_policy_but_never_the_generation_skill():
    from zen.simulation.situation import build, load, situations_dir
    from zen.simulation.realization import opening_skill_text
    sit = load(situations_dir() / "SIT-ESTIMATE-01.yaml"); w = build(sit)
    assert any(p.id == "P-REC" for p in w.scenario.policies)
    prompt = w.agent_system_prompt
    assert "P-REC" in prompt
    skill = opening_skill_text(sit, "outbound")
    assert skill and "OPENING THIS OUTBOUND CALL" in skill
    assert "OPENING THIS OUTBOUND CALL" not in prompt
    assert opening_skill_text(sit, "inbound") == ""


def test_arranging_a_callback_with_a_third_party_is_allowed():
    tr = copy.deepcopy(base())
    a = first(tr, "agent_generated"); a["raw_text"] = a["delivered_text"] = GOOD_OPENING
    first(tr, "stt_final")["text"] = "nahi main unki wife bol rahi hoon"
    tr["events"] = [e for e in tr["events"] if not (e["type"] == "agent_generated" and e["id"] != a["id"])]
    for e in tr["events"]:
        if e["type"] == "tool_call" and e["phase"] != "pre_call":
            e["tool_name"] = "schedule_callback"
    res = check(Trace.model_validate(tr), None, "outbound")
    assert "third_party_action" not in codes(res)
