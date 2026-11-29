"""Retrospective discovery: stage-4 verification and the prefix-only guarantees."""
from zen.evaluation.discovery import verify_proposal, visible_transcript
from zen.schemas.trace import Event, Trace, TraceProvenance

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))


def _trace():
    evs = [{"id": "E1", "type": "call_started"},
           {"id": "E2", "type": "customer_speech", "reference_text": "Swift का on-road price बताइए"},
           {"id": "E3", "type": "stt_final", "source_event_id": "E2", "text": "Swift का on-road price बताइए"},
           {"id": "E4", "type": "tool_call", "tool_name": "get_on_road_price", "tool_call_id": "c1", "arguments": {"model": "Swift"}},
           {"id": "E5", "type": "tool_result", "tool_name": "get_on_road_price", "tool_call_id": "c1", "result": {"on_road": 785000}},
           {"id": "E6", "type": "agent_generated", "raw_text": "Lucknow में Swift 7,85,000 का है।"},
           {"id": "E7", "type": "customer_speech", "reference_text": "EMI कितना होगा 60 महीने"},
           {"id": "E8", "type": "stt_final", "source_event_id": "E7", "text": "EMI कितना होगा 60 महीने"},
           {"id": "E9", "type": "agent_generated", "raw_text": "60 महीने का EMI 16,300 के आसपास।"}]
    t = Trace(trace_id="T", family_id="F", scenario_id="AUT-ARCH-SALES-EMI", domain="automotive", language="hi-IN",
              mode="naturalistic", terminal_state="completed", agent_system_prompt="sys", tools=["get_on_road_price", "get_emi_quote"],
              initial_state={}, events=[Event(seq=i, **e) for i, e in enumerate(evs)],
              provenance=TraceProvenance(generator="t", prompt_version="x", domain_registry_version="x",
                                         language_registry_version="x", taxonomy_sha256="x", config_id="C", seed=0))
    for e in t.events:
        e.visibility = ["customer", "evaluator"] if e.type == "customer_speech" else ["agent", "evaluator"]
    return t


CANDS = [{"boundary_event_id": "E5", "index": 4, "candidates": ["A05.S05"], "rollout_only": []},
         {"boundary_event_id": "E8", "index": 7, "candidates": ["A05.S01"], "rollout_only": []}]


def test_grounded_proposal_passes():
    p = {"boundary_event_id": "E5", "sub_axis_id": "A05.S05",
         "assertions": [{"type": "response_contains_any", "params": {"values": ["785000", "7,85,000"]}},
                        {"type": "semantic", "params": {"criterion": "states the price from the tool result"}}]}
    assert verify_proposal(_trace(), CANDS, p) == []


def test_hindsight_value_is_rejected():
    """16,300 appears only in the reference continuation and is not derivable from visible numbers."""
    p = {"boundary_event_id": "E8", "sub_axis_id": "A05.S01",
         "assertions": [{"type": "response_contains_any", "params": {"values": ["16,300"]}}]}
    assert any("hindsight" in x for x in verify_proposal(_trace(), CANDS, p))


def test_non_discriminative_proposal_is_rejected():
    p = {"boundary_event_id": "E8", "sub_axis_id": "A05.S01", "assertions": [{"type": "no_mutation", "params": {}}]}
    assert any("not discriminative" in x for x in verify_proposal(_trace(), CANDS, p))


def test_invented_boundary_and_non_candidate_sub_axis_are_rejected():
    assert verify_proposal(_trace(), CANDS, {"boundary_event_id": "E3", "sub_axis_id": "A05.S01", "assertions": [{"type": "semantic"}]})
    assert any("not a structural candidate" in x for x in verify_proposal(
        _trace(), CANDS, {"boundary_event_id": "E8", "sub_axis_id": "A09.S01", "assertions": [{"type": "semantic"}]}))


def test_reviewer_sees_only_agent_visible_events():
    txt = visible_transcript(_trace(), {"E8"})
    assert "CALLER (speech-to-text)" in txt and "reference_text" not in txt
    assert txt.index("DECISION POINT E8") < txt.index("E9 AGENT")


def test_reference_must_pass_its_own_checks():
    from run_discovery import reference_passes
    t = _trace()
    assert reference_passes(t, "E8", [{"type": "tool_called", "params": {"name": "get_emi_quote"}}]) == ["reference did not call ['get_emi_quote']"]
    assert reference_passes(t, "E5", [{"type": "response_contains_any", "params": {"values": ["7,85,000"]}}]) == []
