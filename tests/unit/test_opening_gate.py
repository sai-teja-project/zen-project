"""opening-gate/1: the first caller turn of an inbound call must not imply that the agent already spoke."""
import pytest
from zen.simulation.opening import FIRST_TURN_NOTE, check_first_turn, implies_prior_agent, trace_issues


@pytest.mark.parametrize("text", [
    "ji boliye", "haan ji boliye, kya baat hai", "जी बोलिए", "aapne kaha tha ki gaadi kal milegi", "जैसा आपने बताया, बिल ज़्यादा है",
    "haan ji", "ठीक है", "okay", "as you said, the car is ready", "சொல்லுங்க", "చెప్పండి", "ಹೇಳಿ", "പറയൂ", "तुम्ही सांगितलं तसं",
])
def test_reactive_openings_are_flagged(text):
    assert implies_prior_agent(text)


@pytest.mark.parametrize("text", [
    "hello, main apni gaadi ki servicing ke baare mein call kar raha hoon", "नमस्ते, मेरी कार का बिल ज़्यादा आया है",
    "hello? service center?", "வணக்கம், என் வண்டி சர்வீஸ் பத்தி கேக்கணும்", "హలో, నా కారు సర్వీస్ గురించి",
    "namaste ji, mera booking cancel karna hai",
    "Hello, Creta SX, SX(O) ரெண்டுக்கும் Chennai-ல on-road price சொல்லுங்க.", "on-road price batao, Creta ka",   # requests, not reactions
])
def test_normal_openings_pass(text):
    assert not implies_prior_agent(text)


def test_generator_gate_only_before_agent_speech():
    assert check_first_turn(["ji boliye"], [])                                   # nothing heard: rejected
    assert not check_first_turn(["ji boliye"], ["agent: namaste, kaise madad karoon?"])   # agent spoke: fine


def test_customer_check_rejects_reactive_first_turn():
    from zen.simulation import customer_single as CS
    d = {k: "" for k in CS.SCHEMA["required"]}
    d.update({"clean_speech": "जी बोलिए", "spoken_latin": "ji boliye", "chosen_act": next(iter(CS.ACTS))})
    draw = {"length": {"lo": 1, "hi": 30}, "disclosure_budget": 3, "noise_allowed": []}
    c = CS.check(d, private={}, heard=[], agent_played="", draw=draw, motivated=set(), first_turn=True)
    assert any(h.startswith("opening:") for h in c["hard"])
    c2 = CS.check({**d, "clean_speech": "नमस्ते, मेरी गाड़ी का बिल", "spoken_latin": "namaste, meri gaadi ka bill"},
                  private={}, heard=[], agent_played="", draw=draw, motivated=set(), first_turn=True)
    assert not any(h.startswith("opening:") for h in c2["hard"])


def test_first_turn_prompt_says_nobody_spoke():
    from zen.simulation import customer_single as CS
    first = CS.messages([], [], set(), {"length": {"lo": 3, "hi": 10}, "disclosure_budget": 1, "noise_allowed": []})[0].content
    later = CS.messages(["agent: namaste"], [], set(), {"length": {"lo": 3, "hi": 10}, "disclosure_budget": 1, "noise_allowed": []})[0].content
    assert FIRST_TURN_NOTE in first and FIRST_TURN_NOTE not in later
    assert "Answer what you are asked" not in first


def test_trace_gate():
    bad = [{"id": "E1", "type": "call_started"}, {"id": "E2", "type": "customer_speech", "text": "haan ji boliye"}]
    ok_agent_first = [{"id": "E1", "type": "agent_generated", "raw_text": "namaste"}, {"id": "E2", "type": "customer_speech", "text": "haan ji"}]
    good = [{"id": "E2", "type": "customer_speech", "text": "hello, mera bill galat hai"}]
    assert trace_issues(bad, "inbound") and not trace_issues(ok_agent_first, "outbound") and not trace_issues(good, "inbound")


# ---- Engine W (author_mode): same gate, via the shared validator (_check -> validate_trace) and the author prompt
def test_engine_w_prompt_carries_opening_rule():
    from zen.simulation import author_mode as AM
    reg = AM._register()                                                   # the register block actually rendered into SYSTEM
    assert "opening-gate/1" in reg and "ji boliye" in reg and "{register}" in AM.SYSTEM


def test_engine_w_trace_is_rejected_by_validator():
    from types import SimpleNamespace
    from zen.validation.validators import ValidationReport, check_opening
    ev = [SimpleNamespace(id="E1", type="call_started", raw_text=None, text=None, reference_text=None),
          SimpleNamespace(id="E2", type="customer_speech", raw_text=None, text="जी बोलिए", reference_text=None)]
    r = ValidationReport(trace_id="TR-W"); check_opening(SimpleNamespace(events=ev), r)
    assert {e.code for e in r.errors} == {"opening_implies_prior_agent"}
    ok = [ev[0], SimpleNamespace(id="E2", type="customer_speech", raw_text=None, text="नमस्ते, मेरी गाड़ी का बिल ज़्यादा आया है", reference_text=None)]
    r2 = ValidationReport(trace_id="TR-W"); check_opening(SimpleNamespace(events=ok), r2)
    assert not r2.errors


def test_engine_w_runs_the_shared_validator():
    import inspect
    from zen.simulation import author_mode as AM
    assert "_check(rec, world, sb)" in inspect.getsource(AM._run)         # Engine W traces pass validate_trace (incl. check_opening)


# ---- opening-gate/2 (FINAL PLAN A2/A5, ZEN_V2=1)
from zen.simulation.opening import order_issues


def _sp(*turns):
    return [{"id": f"E{k}", "type": "agent_generated" if who == "a" else "customer_speech", ("raw_text" if who == "a" else "text"): t}
            for k, (who, t) in enumerate(turns)]


@pytest.mark.parametrize("pickup", ["हैलो?", "हाँ जी?", "कौन?", "hello?", "haan ji, boliye", "ஹலோ?", "சொல்லுங்க"])
def test_outbound_pickup_then_agent(pickup):
    assert not order_issues(_sp(("c", pickup), ("a", "नमस्ते, मैं Sharma Motors से बोल रही हूँ")), "outbound")


def test_outbound_rejects_agent_first_and_long_first_turn():
    assert order_issues(_sp(("a", "नमस्ते"), ("c", "हाँ")), "outbound")
    assert order_issues(_sp(("c", "हैलो मेरी गाड़ी की सर्विस कब होगी बताइए"), ("a", "जी")), "outbound")
    assert order_issues(_sp(("c", "हैलो?"), ("c", "कौन?")), "outbound")                  # no agent greeting after pickup


def test_inbound_agent_greets_first():
    assert not order_issues(_sp(("a", "नमस्ते, Sharma Motors, बताइए कैसे मदद करूँ?"), ("c", "मेरी गाड़ी का बिल ज़्यादा आया है")), "inbound")
    assert order_issues(_sp(("c", "हैलो, मेरा बिल"), ("a", "जी")), "inbound")


def test_validator_uses_gate_2_only_in_v2(monkeypatch):
    from types import SimpleNamespace
    from zen.validation.validators import ValidationReport, check_opening
    ev = [SimpleNamespace(id="E1", type="customer_speech", raw_text=None, text="हैलो, मेरी गाड़ी का बिल ज़्यादा आया है", reference_text=None),
          SimpleNamespace(id="E2", type="agent_generated", raw_text="जी", text=None, reference_text=None)]
    t = SimpleNamespace(events=ev, domain="automotive", scenario_id=None)
    from zen.registries.domain import load_scenarios
    t.scenario_id = next(k for k, v in load_scenarios("automotive").items() if v.direction == "inbound")
    r = ValidationReport(trace_id="x"); check_opening(t, r); assert not r.errors                     # v1 rule: a valid caller opening
    monkeypatch.setenv("ZEN_V2", "1")
    r = ValidationReport(trace_id="x"); check_opening(t, r); assert {e.code for e in r.errors} == {"opening_order"}


def test_engine_w_v2_prompt(monkeypatch):
    from zen.simulation import author_mode as AM
    monkeypatch.setenv("ZEN_V2", "1")
    reg = AM._register()
    assert "opening-gate/2" in reg and "Inbound: the agent greets first" in reg and "हैलो?" in reg


# ---- screening 2026-12-01: the gate rejected the engine's own Tamil pickup line in 10 of 10 settings (void calls) -----------------------------
import glob as _glob
import json as _json
from pathlib import Path as _Path

_SCREEN = _Path.home() / "zen_experiments/screen-s1/jobs"


def test_every_pickup_line_the_engine_can_say_passes_its_own_opening_gate():
    from zen.engine.v3 import PICKUP as ENGINE
    from zen.simulation.opening import MAX_PICKUP_WORDS, PICKUP
    rejected = [(lang, x) for lang, xs in ENGINE.items() for x in xs if not (PICKUP.match(x) and len(x.split()) <= MAX_PICKUP_WORDS)]
    assert rejected == [], rejected


def _outbound(first: str):
    return [{"type": "call_started"}, {"type": "customer_speech", "id": "E2", "reference_text": first, "text": first},
            {"type": "agent_generated", "id": "E3", "raw_text": "வணக்கம், நான் ஒரு dealer-ல இருந்து பேசுறேன்."}]


def test_the_two_part_tamil_pickup_from_the_void_calls_is_accepted():
    from zen.simulation.opening import order_issues
    assert order_issues(_outbound("ஹலோ, யாரு?"), "outbound") == []
    for line in ("ஆமா, ஹலோ?", "சொல்லுங்க?", "ஹலோ, யார் பேசுறது?", "हेलो, कौन?"):
        assert order_issues(_outbound(line), "outbound") == [], line


def test_the_gate_still_rejects_what_is_not_a_pickup_line():
    from zen.simulation.opening import order_issues
    assert any("not a pickup line" in x for x in order_issues(_outbound("ஹலோ நான் என் வண்டி பத்தி பேசணும் இன்னைக்கு"), "outbound"))   # a full sentence
    assert any("not a pickup line" in x for x in order_issues(_outbound("ஹலோ, ஹலோ, ஹலோ"), "outbound"))                                    # not a pickup pair
    agent_first = [{"type": "agent_generated", "id": "E1", "raw_text": "வணக்கம்"}, {"type": "customer_speech", "id": "E2", "reference_text": "ஹலோ?"}]
    assert any("agent spoke" in x for x in order_issues(agent_first, "outbound"))
    caller_first = [{"type": "customer_speech", "id": "E1", "reference_text": "ஹலோ?"}, {"type": "agent_generated", "id": "E2", "raw_text": "வணக்கம்"}]
    assert any("caller spoke" in x for x in order_issues(caller_first, "inbound"))


import pytest as _pytest


@_pytest.mark.skipif(len(_glob.glob(str(_SCREEN / "*P2602-003/calls/*.json"))) < 10, reason="stored screening calls not present")
def test_all_ten_stored_void_calls_now_pass_the_opening_gate():
    from zen.simulation.opening import order_issues
    files = _glob.glob(str(_SCREEN / "*P2602-003/calls/*.json"))
    assert len(files) >= 10
    for f in files:
        d = _json.loads(open(f).read())
        assert d["plan"]["direction"] == "outbound" and order_issues(d["trace"]["events"], "outbound") == [], f.split("/")[-3]
