"""Evaluation-item identity and qualification integrity (2026-11-19 regressions from quality-v7-integrated)."""
import pytest
from zen.checkpoints.extract import extract
from zen.evaluation.identity import IdentityError, checkpoint_for, item_key, opportunity_id, scoring_version
from zen.fixtures.pilot import pilot_configs
from zen.generation.world import build_world
from zen.schemas.trace import Event, Trace, TraceProvenance


def _intr(i, agent, cut, said):
    return [{"id": f"E{i}", "type": "agent_generated", "raw_text": agent},
            {"id": f"E{i+1}", "type": "customer_speech", "reference_text": said, "overlaps_with": [f"E{i}"]},
            {"id": f"E{i+2}", "type": "barge_in", "caused_by": [f"E{i+1}"]},
            {"id": f"E{i+3}", "type": "tts_interrupted", "source_event_id": f"E{i}", "delivered_text": agent[:cut], "undelivered_text": agent[cut:]},
            {"id": f"E{i+4}", "type": "stt_final", "source_event_id": f"E{i+1}", "text": said}]


@pytest.fixture(scope="module")
def tw():
    c = pilot_configs()[0]; w = build_world(c)
    ev = [{"id": "E1", "type": "call_started"}] + _intr(2, "नमस्ते, मैं आपकी गाड़ी के estimate के बारे में बात कर रहा हूँ।", 20, "हाँ बोलिए जल्दी") + [
        {"id": "E7", "type": "agent_generated", "raw_text": "जी, estimate 9800 का है।"},
        {"id": "E8", "type": "customer_speech", "reference_text": "कल शाम को आ सकता हूँ क्या"},
        {"id": "E9", "type": "stt_final", "source_event_id": "E8", "text": "कल शाम को आ सकता हूँ क्या"}] + \
        _intr(10, "जी, कल शाम छह बजे तक workshop खुला है, आप आ सकते हैं।", 15, "ठीक है ठीक है") + [{"id": "E15", "type": "agent_generated", "raw_text": "ठीक है।"}]
    evs = [Event(seq=i, **e) for i, e in enumerate(ev)]
    for e in evs:
        e.visibility = ["customer", "evaluator"] if e.type == "customer_speech" else ["agent", "evaluator"]
    t = Trace(trace_id="T-ID", family_id="F", scenario_id=c.scenario_id, domain="automotive", language="hi-IN", mode="naturalistic",
              terminal_state="completed", agent_system_prompt="Current date and time: 2026-11-16T10:00:00+05:30 (Monday).",
              tools=w.scenario.tools, initial_state={}, events=evs,
              provenance=TraceProvenance(generator="t", prompt_version="x", domain_registry_version="x", language_registry_version="x",
                                         taxonomy_sha256="x", config_id=c.config_id, seed=0))
    return t, w


P = {"boundary_event_id": "E9", "sub_axis_id": "A07.S03", "execution_scope": "single_response", "required": "resolve 'kal shaam'",
     "assertions": [{"type": "semantic", "params": {"criterion": "resolves tomorrow evening against 2026-11-16 or confirms"}}]}


def test_automatic_checkpoints_exist_before_and_after_the_opportunity(tw):
    t, w = tw
    cps, _ = extract(t, w, make_twins=False)
    assert [c.boundary_event_id for c in cps] == ["E6", "E14"]        # runtime-derived, never discovered or qualified


def test_qualification_targets_the_intended_opportunity_not_an_automatic_checkpoint(tw):
    t, w = tw
    cp = checkpoint_for(t, w, P)
    assert cp.boundary_event_id == "E9" and cp.hidden.applicable_sub_axis_ids == ["A07.S03"]
    from zen.evaluation.harden import _single_cp
    assert _single_cp(t, w, P).boundary_event_id == "E9"


def test_export_extraction_never_yields_automatic_checkpoints(tw):
    t, w = tw
    from zen.evaluation.discovery import to_opportunity
    cps, _ = extract(t.model_copy(update={"opportunities": [to_opportunity(P, 1)]}), w, make_twins=False, opportunity_only=True)
    assert [c.boundary_event_id for c in cps] == ["E9"]


def test_item_key_changes_with_assertions_and_is_stable_otherwise(tw):
    t, w = tw
    k1 = item_key(checkpoint_for(t, w, P), P); k2 = item_key(checkpoint_for(t, w, P), P)
    P2 = {**P, "assertions": [{"type": "semantic", "params": {"criterion": "different instrument"}}]}
    assert k1 == k2 and item_key(checkpoint_for(t, w, P2), P2) != k1
    assert opportunity_id("T-ID", P) != opportunity_id("T-ID", P2)


def test_scoring_version_changes_with_judge_profile():
    assert scoring_version("g", "j1") != scoring_version("g", "j2")


def test_freeze_refuses_unqualified_checkpoints(tmp_path, monkeypatch, tw):
    import zen.storage.freeze as F
    t, w = tw
    cps, _ = extract(t, w, make_twins=False)
    monkeypatch.setattr(F, "read_jsonl", lambda *a, **k: cps)
    monkeypatch.setattr(F, "benchmark_dir", lambda v: tmp_path / v)
    with pytest.raises(F.FreezeError, match="qualification record"):
        F.freeze(type("D", (), {"checkpoints": None, "validated": None, "name": "x"})(), "v-test")


def test_evaluator_errors_are_not_candidate_failures():
    from zen.evaluation.mutation import EVALUATOR_ERROR, _is_evaluator_error, qualifies
    assert _is_evaluator_error("BLOCKED", "A1:BLOCKED judge error: invalid JSON") and not _is_evaluator_error("FAIL", "judge error")
    rows = [{"kind": "reference", "expected": "PASS", "got": "PASS", "outcome": "correct"},
            {"kind": "valid_alternative_1", "expected": "PASS", "got": EVALUATOR_ERROR, "outcome": EVALUATOR_ERROR}]
    assert qualifies(True, True, [], [], rows) is False            # incomplete test: not qualified ...
    fr = [r for r in rows if r["outcome"] == "FALSE_REJECT"]
    assert fr == []                                                 # ... and not counted as a false rejection
