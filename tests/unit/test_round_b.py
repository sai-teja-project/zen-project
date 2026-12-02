"""Round B known answers (owner, 2026-11-27)."""
import asyncio
import json
from types import SimpleNamespace


def test_preconditions_accept_romanised_yes():
    from zen.engine.v2_gates import precondition_issues
    ag = {"id": "E1", "type": "agent_generated", "raw_text": "Complaint-ஐ reopen பண்ணட்டுமா?"}
    call = {"id": "E3", "type": "tool_call", "tool_name": "reopen_complaint"}
    for yes in ("aama pannunga", "sari podunga", "correct podunga", "haan kar do", "seri pannunga"):
        assert not precondition_issues({"events": [ag, {"id": "E2", "type": "stt_final", "text": yes}, call]}), yes
    assert precondition_issues({"events": [ag, {"id": "E2", "type": "stt_final", "text": "கொஞ்சம் கேளுங்க"}, call]})   # a cut-in is not a yes


def test_plates_remapped_in_any_spacing():
    from zen.simulation.author_mode import remap_plates
    assert remap_plates("TN 52 EF 5550 and TN52EF5550", {"TN52EF5550": "TN59EF5550"}) == "TN59EF5550 and TN59EF5550"


def test_plant_fit_requires_the_agent_to_ask():
    from zen.engine.planted_lines import unfit
    pl = {2: {"condition": "caller_act:bridge_word", "said": "okay"}, 3: {"condition": "caller_act:temporal_expression", "said": "kal 5 baje"}}
    t = [{"speaker": "agent", "text": "नमस्ते, Awadh Motors से बोल रही हूँ।"}, {"speaker": "customer", "said": "hello"},
         {"speaker": "agent", "text": "booking ready है।"}, {"speaker": "customer", "said": "okay"},
         {"speaker": "agent", "text": "callback कब करूँ?"}, {"speaker": "customer", "said": "kal 5 baje"}]
    u = unfit(t, pl)
    assert 2 in u and 3 not in u                                       # bridge word answered no question; the time was asked for


def test_recognised_script_per_turn():
    from zen.simulation.author_mode import recog_scripts, script_kind
    # stt-profile/1 (owner fix 4, amendment A7): one deployment profile per call; no per-turn draw
    hi = recog_scripts({"plan_id": "X"}, "hi-IN"); ta = recog_scripts({"plan_id": "Y"}, "ta-IN", 400)
    assert len(set(hi)) == 1 and len(set(ta)) == 1 and set(hi) | set(ta) <= {"native", "romanised", "mixed"}
    assert script_kind("mera booking BK-1815 hai") == "latin" and script_kind("என் வண்டி இன்னும் வரலை") == "native"


def test_audit_gate_parses_and_maps_turns():
    from zen.engine.audit_gate import audit
    class C:
        async def complete(self, req):
            return SimpleNamespace(text='```json\n{"failures": [{"item": "promise_without_action", "turn": 3, "reason": "promised a transfer"}]}\n```')
    turns = [{"speaker": "agent", "text": "a"}, {"speaker": "customer", "said": "b"}, {"speaker": "agent", "text": "c"}, {"speaker": "agent", "text": "transfer karti hoon"}]
    out = asyncio.run(audit(turns, {"plan_id": "T", "conditions": []}, "hi-IN", C()))
    assert list(out) == [3] and "(A1)" in out[3][0]
    class E:
        async def complete(self, req): return SimpleNamespace(text='{"failures": []}')
    assert asyncio.run(audit(turns, None, "hi-IN", E())) == {}
