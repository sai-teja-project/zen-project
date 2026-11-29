"""Regression: exact Q1 integrity failures (2026-11-20). Tool SUCCESS is not AUTHORIZATION; free-text tool arguments
carry information provenance; structural validity alone does not make a trace eligible."""
import json
from pathlib import Path

import pytest

from zen.schemas.trace import Trace
from zen.simulation.audit import trace_gate
from zen.simulation.situation import build, load, situations_dir
from zen.validation.validators import validate_trace

FX = Path(__file__).parents[1] / "fixtures/q1_integrity"


def _codes(name):
    rec = json.loads((FX / f"{name}.json").read_text())
    if not (situations_dir() / f"{rec['situation_id']}.yaml").exists():
        pytest.skip("synthesized situation not registered on this host")
    t = Trace.model_validate(rec["trace"]); w = build(load(situations_dir() / f"{rec['situation_id']}.yaml"))
    return {(e.code, e.event_id) for e in validate_trace(t, w).errors}, rec


def test_pre_call_repair_approval_and_document_dispatch_are_unauthorized():
    codes, rec = _codes("SYN-414605FD__A__a1")
    assert ("unauthorized_pre_call_mutation", "E8") in codes      # approve_estimate_items before the call
    assert ("unauthorized_pre_call_mutation", "E10") in codes     # send_document before the call
    assert trace_gate(rec)["status"] == "invalid"


def test_transfer_summary_leaking_private_availability_is_caught():
    codes, rec = _codes("SIT-COMPLAINT-01__A__a1")
    assert ("argument_private_leak", "E23") in codes
    assert not trace_gate(rec)["eligible"]


def test_clean_method_a_trace_is_not_flagged():
    codes, rec = _codes("SIT-SALES-01__A__a1")
    assert not {c for c, _ in codes} & {"unauthorized_pre_call_mutation", "action_without_consent", "argument_private_leak"}
    assert trace_gate(rec)["eligible"]


def test_semantic_defect_alone_blocks_eligibility():
    _, rec = _codes("SIT-SALES-01__A__a1")
    rec = json.loads(json.dumps(rec))
    rec.setdefault("validation", {}).setdefault("semantic_review", {})["findings"] = [
        {"kind": "defect", "category": "illegitimate_inference", "event_id": "E5"}]
    g = trace_gate(rec)
    assert g["status"] == "pending_review" and not g["eligible"]


def test_scheduled_backend_fault_replays_as_timeout_not_mismatch():
    codes, rec = _codes("Q2T_SYN-2617A067-L__C__a1")
    assert not any(c == "tool_result_mismatch" for c, _ in codes)
    assert any(e["type"] == "tool_error" for e in rec["trace"]["events"])


def test_method_a_requires_agent_view_check_and_blocks_on_customer_fact():
    _, rec = _codes("SIT-SALES-01__A__a1")
    rec = {**rec, "method": "A"}
    assert trace_gate(rec)["status"] == "pending_review"                       # not run -> fail closed
    assert trace_gate(rec, {"customer_fact_defects": []})["eligible"]
    g = trace_gate(rec, {"customer_fact_defects": [{"event_id": "E9", "kind": "customer_fact"}]})
    assert not g["eligible"] and "agent_view:customer_fact@E9" in g["reasons"]
