import asyncio, types
import pytest
from zen.simulation import batch_quota as BQ, customer_single as CS, event_schedule as ES, realism_enforce as RE

SIT = lambda i: types.SimpleNamespace(id=f"S{i}", seed=1, archetype="AUT-ARCH-ESTIMATE", domain="automotive", world_events=[])
TOOLS = ["get_job_card", "get_delivery_estimate", "approve_estimate_items", "send_document"]

def test_schedule_rates_and_on_flow_tools():
    P = [ES.Schedule(SIT(i), TOOLS).planned for i in range(1500)]
    r = lambda k: sum(k in p for p in P) / 1500
    assert .36 < r("no_input") < .44 and .19 < r("agent_interrupted") < .27
    for p in P:
        t = [p[k]["tool"] for k in ("tool_result_late", "tool_timeout") if k in p]
        assert "send_document" not in t and len(set(t)) == len(t)

def test_schedule_is_seeded_deferred_and_reports_missing():
    a, b = ES.Schedule(SIT(3), TOOLS), ES.Schedule(SIT(3), TOOLS); assert a.planned == b.planned
    a.planned = {"no_input": {"from_turn": 2}}
    assert not a.pending("no_input", 1) and a.pending("no_input", 2) and a.pending("no_input", 9)
    assert a.finish([])["missing"] == ["no_input"]
    a.witnessed["no_input"] = "E9"; assert not a.pending("no_input", 9) and not a.finish([])["missing"]

def test_off_by_default(monkeypatch):
    monkeypatch.delenv("ZEN_EVENT_SCHEDULE", raising=False); monkeypatch.delenv("ZEN_AGENT_LINT", raising=False)
    assert not ES.on() and not RE.lint_on()

def _plan(n, types_n, second):
    return [{"package": f"P{i % types_n}", "targets": ["A"] + ([BQ.SECOND] if i < second else [])} for i in range(n)]

def test_quota_failures_are_reported():
    ok = BQ.assign("b", 30); assert not BQ.problems(_plan(30, 20, 9), ok)
    assert BQ.problems(_plan(30, 10, 9), ok) and BQ.problems(_plan(30, 20, 8), ok)
    assert BQ.problems(_plan(30, 20, 9), [ok[0]] * 30)
    assert len({s["agent_gender"] for s in ok}) == 2

def test_lint_hits():
    assert RE.lint("System में दिख रहा है।") == ["internal_word"] and RE.lint("Please hold the line. ठीक है।") == ["english_only_sentence"]
    assert RE.lint("आज आएँगे? या कल?") == ["two_questions"] and RE.lint("जी, हो गया।") == []
    assert not RE.lint("Please continue in English now.", english_ok=True)
    assert "over_35_words" in RE.lint("शब्द " * 40)

def test_examples_pass_their_own_lint():
    for x in RE.EXAMPLES.splitlines():
        if x.startswith("- "): assert not [h for h in RE.lint(x[2:]) if h != "two_questions"], x

def test_lint_rewrite_must_clear_the_hit():
    class C:
        def __init__(s, t): s.t = t
        async def complete(s, r): return types.SimpleNamespace(text=s.t, model="m")
    old = "System में अगला slot दस बजे है।"
    out, i = asyncio.run(RE.shorten(C("System में slot दस बजे है।"), old, "r", ["internal_word"])); assert out == old and not i["applied"]
    out, i = asyncio.run(RE.shorten(C("अगला slot दस बजे है।"), old, "r", ["internal_word"])); assert i["applied"]

def test_world_region_override_leaves_no_default_city():
    import json
    from zen.generation.world import build_world
    from zen.schemas.config import ScenarioConfig
    w = build_world(ScenarioConfig(domain="automotive", scenario_id="AUT-ARCH-RESCHEDULE", language="hi-IN", seed=500, config_id="x", family_id="x", customer={"name": "A B", "region": {**BQ.REGIONS[2], "agent_names": ["Swati"]}}))
    t = w.agent_system_prompt + json.dumps(w.initial_state); assert "Jaipur" in t and "Lucknow" not in t and "Swati" in t

def test_moves_and_turn_target(monkeypatch):
    monkeypatch.setenv("ZEN_GROUNDING", "enforced"); monkeypatch.setenv("ZEN_EVENT_SCHEDULE", "1")
    D = [CS.draws(types.SimpleNamespace(id=f"S{i}", seed=1), 5) for i in range(1000)]
    assert .008 < sum(d["move"] == "reask" for d in D) / 1000 < .06 and all(3 <= d["turn_target"] <= 18 for d in D)
