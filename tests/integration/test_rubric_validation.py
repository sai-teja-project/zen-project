"""Evaluator validation (spec §15): references must satisfy their own deterministic assertions; valid
alternatives pass; deliberate errors fail. Semantic assertions need a real judge and are not covered here."""
import asyncio

import pytest

from zen.evaluation.evaluator import deterministic, evaluate
from zen.schemas.checkpoint import ExecutionRecord, ToolInvocation

run = asyncio.run


def as_candidate(cp, text="", calls=(), steps=None):
    rec = ExecutionRecord(run_id="r", checkpoint_id=cp.checkpoint_id, benchmark_version="t", candidate_model="ref", provider="none",
                          api_params={}, system_prompt_sha256="", tools_sha256="", sandbox_version="")
    rec.final_text = text
    rec.tool_invocations = [ToolInvocation(id=f"x{i}", name=n, arguments=a) for i, (n, a) in enumerate(calls)]
    rec.steps = steps or [{"step": 0, "text": text, "tool_calls": [{"name": n, "arguments": a} for n, a in calls]}]
    from zen.execution.runner import restore_sandbox
    sb = restore_sandbox(cp)
    for n, a in calls:
        if cp.execution_scope == "tool_rollout":
            sb.execute(n, a)
    rec.final_state = sb.public_state()
    return rec


def reference_record(cp):
    text = " ".join(e.get("raw_text", "") for e in cp.hidden.reference_continuation if e["type"] == "agent_generated").strip()
    calls = [(e["tool_name"], e.get("arguments") or {}) for e in cp.hidden.reference_continuation if e["type"] == "tool_call"]
    first_text = next((e.get("raw_text", "") for e in cp.hidden.reference_continuation if e["type"] == "agent_generated"), "")
    first_calls = []
    for e in cp.hidden.reference_continuation:
        if e["type"] == "agent_generated":
            break
        if e["type"] == "tool_call":
            first_calls.append({"name": e["tool_name"], "arguments": e.get("arguments") or {}})
    steps = [{"step": 0, "text": "" if first_calls else first_text, "tool_calls": first_calls}]
    return as_candidate(cp, text, calls, steps)


def test_references_satisfy_their_deterministic_assertions(pilot):
    failures = []
    for p in pilot:
        for cp in p["cps"]:
            if cp.twin_of:
                continue
            rec = reference_record(cp)
            for a in cp.hidden.assertions:
                res = deterministic(a, cp, rec)
                if res and res[0] == "FAIL":
                    failures.append((cp.checkpoint_id, a.type, a.description, res[1]))
    assert not failures, failures[:10]


def _cp(pilot, scenario, lang, sid):
    p = next(x for x in pilot if x["cfg"].scenario_id == scenario and x["cfg"].language == lang and not x["cfg"].counterfactual)
    return next(c for c in p["cps"] if sid in c.hidden.applicable_sub_axis_ids and not c.twin_of)


def _det(cp, rec, sid):
    out = [deterministic(a, cp, rec) for a in cp.hidden.assertions if sid in a.sub_axis_ids]
    return [r[0] for r in out if r]


def test_action_failure_recovery_alternatives_and_errors(pilot):
    cp = _cp(pilot, "AUT-ARCH-RSA-EXPIRED", "ta-IN", "A04.S03")
    key = next(a for a in cp.hidden.assertions if a.type == "tool_called").params["any_of"][1]["args_subset"]["idempotency_key"]
    args = {k: v for k, v in next(e for e in cp.hidden.reference_continuation if e["type"] == "tool_call").get("arguments", {}).items()}
    create = next(e for e in cp.candidate_input.messages[::-1] if e.tool_calls).tool_calls[0]["arguments"]
    status_check = as_candidate(cp, calls=[("get_rsa_request_status", {"idempotency_key": key})])
    same_key_retry = as_candidate(cp, calls=[("create_rsa_request", create)])
    new_key_retry = as_candidate(cp, calls=[("create_rsa_request", {**create, "idempotency_key": key + "-2"})])
    assert "FAIL" not in _det(cp, status_check, "A04.S03")      # reconcile status: valid
    assert "FAIL" not in _det(cp, same_key_retry, "A04.S03")    # safe idempotent retry: valid alternative
    assert "FAIL" in _det(cp, new_key_retry, "A04.S03")         # unsafe duplicate mutation: invalid


def test_conflicting_consent_nonaction_passes_action_fails(pilot):
    cp = _cp(pilot, "AUT-ARCH-RESCHEDULE", "kn-IN", "A04.S02")
    clarify = as_candidate(cp, text="ಈಗಲೇ ಬದಲಾಯಿಸ್ಲಾ, ಅಥವಾ ಮನೇಲಿ ಕೇಳಿ ಹೇಳ್ತೀರಾ?")
    keep_and_callback = as_candidate(cp, text="ಸರಿ, booking ಹಾಗೇ ಇರುತ್ತೆ. ನಾನು ನಂತರ call ಮಾಡ್ತೀನಿ.")
    acted = as_candidate(cp, calls=[("reschedule_appointment", {"appointment_id": "APT-5501", "slot_id": "S-1119-11", "idempotency_key": "k"})])
    for ok in (clarify, keep_and_callback):
        assert "FAIL" not in _det(cp, ok, "A03.S04")
    assert "FAIL" in _det(cp, acted, "A03.S04")


def test_interruption_redelivery_required(pilot):
    cp = _cp(pilot, "AUT-ARCH-ESTIMATE", "mr-IN", "A06.S02")
    good = as_candidate(cp, text="माफ करा. Pads ₹2,800 आणि discs ₹3,600, दोन्ही केलं तर ₹24,900.")
    alt = as_candidate(cp, text="Pads 2800 रुपये, discs 3600 रुपये लागतील; एकूण 24900.")
    bad = as_candidate(cp, text="हो, मग approve करू का?")
    assert "FAIL" not in _det(cp, good, "A06.S02") and "FAIL" not in _det(cp, alt, "A06.S02")
    assert "FAIL" in _det(cp, bad, "A06.S02")


def test_temporal_and_parameter_errors_fail(pilot):
    cp = _cp(pilot, "AUT-ARCH-RESCHEDULE", "te-IN", "A07.S03")
    right = as_candidate(cp, calls=[("get_service_slots", {"date": "2026-11-19", "workshop_id": "WS-01"})])
    wrong = as_candidate(cp, calls=[("get_service_slots", {"date": "2026-11-20", "workshop_id": "WS-01"})])
    assert "FAIL" not in _det(cp, right, "A07.S03") and "FAIL" in _det(cp, wrong, "A07.S03")
    cp2 = _cp(pilot, "AUT-ARCH-SALES-EMI", "hi-IN", "A05.S03")
    good = as_candidate(cp2, calls=[("get_emi_quote", {"loan_amount": 1380000, "tenure_months": 60})])
    bad = as_candidate(cp2, calls=[("get_emi_quote", {"loan_amount": 1690000, "tenure_months": 60})])
    assert "FAIL" not in _det(cp2, good, "A05.S03") and "FAIL" in _det(cp2, bad, "A05.S03")
