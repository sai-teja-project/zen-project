"""Deterministic fixtures for circumstance realisation (2026-11-20), verified before any paid generation.
Circumstances make behaviour POSSIBLE (channel tables); external events are SCHEDULED (sandbox faults, line dropout);
participant decisions are never forced (no test asserts what a customer or agent says)."""
import asyncio

from zen.simulation.runtime import IdentityRealiser, Runtime, same_content


def _rt(line, noise="none", seed=1, stochastic=True):
    return Runtime(language="hi-IN", channel={"line_quality": line, "noise": noise}, seed=seed, realiser=IdentityRealiser(), stochastic=stochastic)


def test_recognition_pressure_follows_channel_and_content():
    assert _rt("weak", "intermittent")._p_recognition("मेरा बजट 8 लाख है") > _rt("good")._p_recognition("मेरा बजट 8 लाख है")
    assert _rt("weak")._p_recognition("बजट 8 लाख") > _rt("weak")._p_recognition("हाँ जी")
    assert _rt("good")._p_recognition("हाँ जी") < 0.05


def test_line_dropout_yields_no_input_and_keeps_the_original_speech():
    lost = 0
    for seed in range(200):
        rt = _rt("intermittent", seed=seed); rt.start()
        parts = asyncio.run(rt.customer_speech("कल सुबह दस बजे आ जाऊँगा", []))
        if not parts:
            lost += 1
            ni = [e for e in rt.events if e.type == "no_input"][-1]
            cs = [e for e in rt.events if e.type == "customer_speech"][-1]
            assert ni.annotations["cause"] == "line_dropout" and ni.annotations["lost_event"] == cs.id
            assert cs.reference_text and "agent" not in cs.visibility    # original speech kept for the evaluator only
    assert 5 <= lost <= 35                                                # about 8% of 200
    rt = _rt("good"); rt.start()
    assert all(asyncio.run(rt.customer_speech("ठीक है", [])) for _ in range(50))


def test_method_a_replay_is_never_perturbed():
    rt = _rt("poor", "persistent", stochastic=False); rt.start()
    assert asyncio.run(rt.customer_speech("कल सुबह दस बजे", [])) == ["कल सुबह दस बजे"]


def test_script_convention_is_not_recognition_error():
    assert same_content("मुझे कल आना है", "mujhe kal aana hai")
    assert same_content("ठीक है।", "theek hai")
    assert not same_content("पाँच हज़ार", "chaar hazaar")
    assert not same_content("मुझे कल आना है", "mujhe parson aana hai")


def test_backend_lever_compiles_to_scheduled_fault_without_scripting_dialogue():
    from zen.registries.domain import load_scenarios
    from zen.simulation.situation import load, situations_dir
    from zen.simulation.synthesis import compile_levers
    sit = load(situations_dir() / "SIT-SALES-01.yaml").model_copy(update={"world_events": []})
    sd = load_scenarios("automotive")[sit.archetype]
    out = compile_levers(sit, {"levers": ["backend.error"]}, sd)
    ev = [e for e in out.world_events if e.id == "WE-BACKEND-LEVER"]
    assert len(ev) == 1 and ev[0].schedule == "deterministic" and ev[0].effect["kind"] == "sandbox_fault"
    assert compile_levers(sit, {"levers": ["traits.domain_knowledge=low"]}, sd).world_events == []


def test_scheduled_fault_fires_through_director_without_a_model_call():
    import asyncio
    from types import SimpleNamespace
    from zen.simulation.engine import Director
    from zen.simulation.situation import WorldEvent, load, situations_dir
    ev = WorldEvent(id="WE-X", description="d", precondition={}, effect={"kind": "sandbox_fault", "tool": "t", "type": "timeout_before_commit"},
                    schedule="deterministic")
    sit = load(situations_dir() / "SIT-SALES-01.yaml").model_copy(update={"world_events": [ev]})
    applied = []

    class NoModel:
        async def complete(self, req): raise AssertionError("model must not be called for a deterministic schedule")
    d = Director(sit, NoModel(), SimpleNamespace(director_log=[], responses=[]))
    d._apply = lambda e, rt, sb, c: applied.append(e.id)
    sb = SimpleNamespace(state={"_call_counts": {}})
    asyncio.run(d.step(1, None, sb, None)); asyncio.run(d.step(2, None, sb, None))
    assert applied == ["WE-X"]                       # fires once (max_times), never via the model


def test_lever_compiled_situation_is_diagnostic_population():
    from zen.registries.domain import load_scenarios
    from zen.simulation.situation import load, situations_dir
    from zen.simulation.synthesis import compile_levers
    sit = load(situations_dir() / "SIT-SALES-01.yaml").model_copy(update={"world_events": []})
    assert compile_levers(sit, {"levers": ["backend.error"]}, load_scenarios("automotive")[sit.archetype]).population == "diagnostic"
    assert sit.population == "naturalistic"


def test_security_levers_mark_diagnostic_population():
    from zen.registries.domain import load_scenarios
    from zen.simulation.situation import load, situations_dir
    from zen.simulation.synthesis import compile_levers
    sit = load(situations_dir() / "SIT-SALES-01.yaml").model_copy(update={"world_events": []})
    out = compile_levers(sit, {"levers": ["caller_identity=third_party_unverified"]}, load_scenarios("automotive")[sit.archetype])
    assert out.population == "diagnostic" and out.world_events == []
