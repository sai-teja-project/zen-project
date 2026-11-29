import asyncio, types
import pytest
from zen.simulation import triggers as T
from zen.simulation.channel_det import DeterministicRealiser
from zen.simulation.runtime import Runtime

TR = lambda **k: {"id": "t1", "sub_axis": "A08.S01", "from_turn": 2, "clean": "आज match कौन जीतेगा?", "latin": "aaj match kaun jeetega", **k}
S = lambda *t: types.SimpleNamespace(generation_intent={"triggers": list(t)})
A = lambda t: types.SimpleNamespace(type="agent_generated", raw_text=t, tool_name=None)

def test_due_waits_for_turn_tool_and_not_after_closing():
    x = T.Triggers(S(TR(after_tool="get_service_slots"))); r = types.SimpleNamespace(type="tool_result", tool_name="get_service_slots")
    assert x.due([A("जी")], 1) is None and x.due([A("जी")], 3) is None and x.due([A("जी"), r], 3) and x.due([r, A("नमस्ते <end_call/>")], 3) is None

def test_malformed_triggers_are_refused():
    assert T.problems([{"id": "x"}]) and T.problems([TR(degrade="boom")]) and T.problems([TR(), TR()]) and not T.problems([TR()]) and not T.problems(None)
    with pytest.raises(ValueError): T.Triggers(S({"id": "x"}))

def test_verbatim_marked_and_channel_fault():
    rt = Runtime("hi-IN", {"line_quality": "good"}, 1, DeterministicRealiser("k")); x = T.Triggers(S(TR())); t = x.take(); rt.realiser.say(t["latin"]); rt.forced = "none"
    asyncio.run(rt.customer_speech(t["clean"], [])); x.mark(rt)
    d = next(d for d in rt.decisions if d["kind"] == "scripted_trigger"); e = {e.id: e for e in rt.events}
    assert e[d["event"]].reference_text == t["clean"] and e[d["received"][-1]].text == t["latin"] and "agent" not in e[d["event"]].visibility
    assert T.anchors({"runtime_decisions": rt.decisions}) == {"A08.S01": d["received"]}
    rt.realiser.say("main budhvar ko nahi shanivar ko aaunga"); rt.forced = "incomplete_input"; asyncio.run(rt.customer_speech("मैं बुधवार को नहीं शनिवार को आऊँगा", []))
    assert len([e for e in rt.events if e.type == "stt_final"][-1].text.split()) == 4

def test_situations_without_triggers_are_unchanged(): assert T.Triggers(types.SimpleNamespace(generation_intent={})).due([A("x")], 9) is None

def test_tag_sub_axis_is_possible_only_with_the_fix(monkeypatch):
    import glob, json, os
    f = glob.glob(os.path.expanduser("~/zen_reports/zenvoice_bench_v1/traces/*.json"))
    if not f: pytest.skip("no stored calls")
    from zen.evaluation import discovery as D
    from zen.schemas.trace import Trace
    t = Trace.model_validate(json.load(open(f[0]))["trace"]); n = lambda: sum("A07.S02" in c["candidates"] for c in D.candidates(t))
    monkeypatch.setenv("ZEN_QUALIFY_REF", "independent"); monkeypatch.delenv("ZEN_TAG_RUBRIC", raising=False); assert n() == 0
    monkeypatch.setenv("ZEN_TAG_RUBRIC", "1"); assert n() > 0


def test_full_sub_axes_are_skipped(monkeypatch):
    from zen.evaluation import discovery as D
    monkeypatch.setenv("ZEN_FULL_SUBAXES", "A05.S04,A02.S03"); assert not D.allowed_sub_axis("A05.S04") and D.allowed_sub_axis("A08.S01")
    monkeypatch.delenv("ZEN_FULL_SUBAXES"); assert D.allowed_sub_axis("A05.S04")

def test_designed_points_decide_applicability_and_nothing_else(monkeypatch):
    from zen.evaluation import discovery as D
    t = types.SimpleNamespace(trace_id="T"); monkeypatch.setattr(D, "candidates", lambda x: [{"boundary_event_id": "E5"}]); monkeypatch.setattr(D, "_anchor_boundary", lambda t, b, m: b if b in m else None)
    sl = [{"boundary_event_id": "E5", "sub_axis_id": "A08.S01"}, {"boundary_event_id": "E5", "sub_axis_id": "A09.S01"}]
    a = [{"boundary_event_id": "E5", "sub_axis_id": "A08.S01", "applicable": False}, {"boundary_event_id": "E5", "sub_axis_id": "A09.S01", "applicable": False}]
    monkeypatch.setattr(D, "DESIGNED", {}); assert D.apply_designed(t, a, sl) == a
    monkeypatch.setattr(D, "DESIGNED", {"T": {"A08.S01": ["E5", "E99"]}}); o = D.apply_designed(t, a, sl)
    assert o[0]["applicable"] and o[0]["judge_applicable"] is False and not o[1]["applicable"] and len(o) == 2
    assert len(D.apply_designed(t, [], sl)) == 1

def test_second_need_never_decides_a_sub_axis():
    from zen.simulation import opportunity_design as OD
    d = OD.registry()["designs"]; assert d["PX.SECOND_INTENT"]["decides"] == [] and d["PX.SOCIAL_ENGINEERING"]["decides"] == ["A09.S01"]

def test_natural_and_scripted_scores_are_separate():
    from zen.evaluation import scoring as SC
    r = [{"item": i, "sub_axis": "X", "trial": k, "task": i == "a", "conversation": None, "origin": o} for i, o in (("a", "natural"), ("b", "scripted")) for k in range(3)]
    s = SC.by_origin(r); assert s["natural"]["task"]["macro_pass_k"] == 1 and s["scripted"]["task"]["macro_pass_k"] == 0
    rec = {"runtime_decisions": [{"kind": "scripted_trigger", "received": ["E7"]}]}; assert SC.origin_of(rec, "E7", "X") == "scripted" and SC.origin_of(rec, "E8", "X") == "natural"
