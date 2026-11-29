"""Observation invariant: what the reference agent saw == what a candidate is shown. Replay may not silently enrich
tool observations; omitted fields are filled only when already visible or by an explicit reviewed decision."""
import copy

import pytest

from zen.checkpoints.interface import render
from zen.fixtures.pilot import pilot_configs
from zen.generation.world import build_world
from zen.schemas.trace import Event, Trace, TraceProvenance
from zen.validation.validators import ValidationReport, replay_tools, validate_trace


@pytest.fixture(scope="module")
def world():
    return build_world(next(c for c in pilot_configs() if c.scenario_id == "AUT-ARCH-ESTIMATE" and c.language == "hi-IN"))


def _trace(world, result, *, agent_after="ठीक है।", call="approve_estimate_items", args=None, tid="T-OBS"):
    args = args or {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "k1"}
    evs = [{"id": "E1", "type": "call_started"},
           {"id": "E2", "type": "agent_generated", "raw_text": "नमस्ते, approval record कर रही हूँ।"},
           {"id": "E3", "type": "tool_call", "tool_name": call, "tool_call_id": "c1", "arguments": args},
           {"id": "E4", "type": "tool_result", "tool_name": call, "tool_call_id": "c1", "result": result},
           {"id": "E5", "type": "agent_generated", "raw_text": agent_after}]
    st = copy.deepcopy(world.initial_state)
    return Trace(trace_id=tid, family_id="F", scenario_id=world.cfg.scenario_id, domain="automotive", language="hi-IN",
                 mode="naturalistic", terminal_state="completed", agent_system_prompt=world.agent_system_prompt,
                 tools=[s["name"] for s in world.tool_schemas], initial_state=st, fault_plan=[],
                 events=[Event(seq=i, **e) for i, e in enumerate(evs)],
                 provenance=TraceProvenance(generator="test", prompt_version="x", domain_registry_version="x",
                                            language_registry_version="x", taxonomy_sha256="x", config_id="C", seed=0))


def _replay(world, t):
    r = ValidationReport(t.trace_id)
    replay_tools(t, world, r)
    return r


def _real(world, call="approve_estimate_items", args=None):
    args = args or {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "k1"}
    return world.sandbox(copy.deepcopy(world.initial_state), []).execute(call, args).result


def test_missing_field_with_new_information_is_an_error(world):
    real = _real(world)
    assert "promised_delivery" in real  # labour_hours moves the delivery time
    authored = {k: v for k, v in real.items() if k != "promised_delivery"}
    t = _trace(world, authored)
    r = _replay(world, t)
    assert [i.code for i in r.errors] == ["observation_mismatch"]
    assert "promised_delivery" not in t.events[3].result  # nothing was silently added


def test_missing_field_already_visible_is_completed_with_provenance(world):
    real = _real(world)
    authored = {k: v for k, v in real.items() if k != "job_card_id"}  # echo of the argument
    t = _trace(world, authored)
    r = _replay(world, t)
    assert not r.errors and t.events[3].result == real
    assert t.events[3].annotations["fields_added_by_replay"] == ["job_card_id"]


def test_extra_fabricated_field_is_rejected(world):
    t = _trace(world, {**_real(world), "discount": 500})
    assert "tool_result_mismatch" in {i.code for i in _replay(world, t).errors}


def test_incorrect_value_is_rejected(world):
    t = _trace(world, {**_real(world), "approved_total": 99999})
    assert "tool_result_mismatch" in {i.code for i in _replay(world, t).errors}


def test_nested_missing_leaf_is_detected(world):
    real = _real(world, "get_job_card", {"job_card_id": "JC-7781"})
    authored = copy.deepcopy(real)
    del authored["items"][1]["description"]
    t = _trace(world, authored, call="get_job_card", args={"job_card_id": "JC-7781"})
    r = _replay(world, t)
    assert r.errors and r.errors[0].code == "observation_mismatch" and "items.1.description" in r.errors[0].message


def test_changed_tool_schema_surfaces_as_mismatch(world):
    """A trace authored against an older tool contract (no promised_delivery) is not silently upgraded."""
    old = {k: v for k, v in _real(world).items() if k != "promised_delivery"}
    assert _replay(world, _trace(world, old)).errors


def test_reference_grounded_only_in_replay_added_value_is_caught(world):
    """The agent states the new delivery hour although its authored observation never contained it."""
    old = {k: v for k, v in _real(world).items() if k != "promised_delivery"}
    t = _trace(world, old, agent_after="गाड़ी शाम 7 बजे तक ready होगी।")
    r = validate_trace(t, world)
    assert {"observation_mismatch"} <= {i.code for i in r.errors}


def test_candidate_view_never_shows_more_than_the_reference_saw(world):
    old = {k: v for k, v in _real(world).items() if k != "promised_delivery"}
    t = _trace(world, old)
    validate_trace(t, world)
    shown = " ".join(m.content or "" for m in render(t.events))
    assert "19:00" not in shown and "promised_delivery" not in shown


def test_reviewed_decision_allows_completion_and_is_recorded(world, tmp_path, monkeypatch):
    import zen.paths
    (tmp_path / "repairs").mkdir()
    (tmp_path / "repairs" / "observation_decisions.yaml").write_text(
        "decisions:\n  - {dataset: x, trace: T-OBS, event: E4, fields: [promised_delivery], decision: accept_completion, rationale: test}\n")
    monkeypatch.setattr(zen.paths, "DATA", tmp_path)
    old = {k: v for k, v in _real(world).items() if k != "promised_delivery"}
    t = _trace(world, old)
    r = _replay(world, t)
    assert not r.errors and "observation_completed_by_decision" in {w.code for w in r.warnings}
    assert t.events[3].annotations["completion_decision"] == "test"


def test_tool_error_vs_result_changes_applicability(world):
    """If the real system returns an error where the author wrote a result, the observation (and therefore
    which sub-axes apply, e.g. A04.S03 failure recovery) differs: that must be a hard mismatch."""
    t = _trace(world, {"job_card_id": "JC-9999"}, call="get_job_card", args={"job_card_id": "JC-9999"})
    assert "tool_result_mismatch" in {i.code for i in _replay(world, t).errors}
