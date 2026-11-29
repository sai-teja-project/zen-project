"""Evaluation status reporting (eval-status/1). One status per displayed (decision, sub-axis) pair; a placement that nobody reviewed is
never called rejected. Reads stored downstream output only."""
from __future__ import annotations

from collections import Counter
from typing import Any

VERSION = "eval-status/1"
STATUSES = ("qualified", "mutation_rejected", "reference_disputed", "evaluator_error", "verification_rejected", "applicable_not_proposed", "reviewed_not_measurable",
            "reviewed_not_applicable", "review_missing", "unsupported_scorer", "not_reviewed_call_gate", "not_reviewed_cap", "not_shortlisted")
EVERY_TURN = ("A01.S01", "A02.S02", "A02.S03", "A02.S04", "A07.S01", "A08.S02")      # formatting etc.: never also a checkpoint marker
CODE_CHECKED = ("A02.S03", "A07.S01")                                                 # executed by code; the others have NO score
MUT = {"verified": "qualified", "rejected_by_mutation": "mutation_rejected", "rejected": "mutation_rejected", "mutation_error": "evaluator_error",
       "evaluator_error": "evaluator_error", "reference_disputed": "reference_disputed"}


def next_decision(events: list[dict]) -> dict[str, str | None]:
    nxt, out = None, {}
    for e in reversed(events):
        out[e["id"]] = nxt
        if e["type"] in ("agent_generated", "tool_call"):
            nxt = e["id"]
    return out


def status(down: dict[str, Any], events: list[dict], decision: str, sid: str, contract_status: str = "supported") -> str:
    x = down.get("discovery") or {}; nd = next_decision(events)
    at = lambda rows, b="boundary_event_id", s="sub_axis_id": next((r for r in rows if nd.get(r.get(b)) == decision and r.get(s) == sid), None)
    m = at((down.get("hardened") or {}).get("mutation_log") or [], "boundary", "sub_axis")
    if m:
        return MUT.get(m.get("status"), "evaluator_error")
    if at(x.get("rejected_by_verification") or []):
        return "verification_rejected"
    a = at([r for r in x.get("assessments") or [] if isinstance(r, dict)])
    if a and not a.get("applicable"):
        return "reviewed_not_applicable"
    if a and not a.get("measurable"):
        return "reviewed_not_measurable"
    if a:
        return "applicable_not_proposed"
    if "boundaries" not in x:
        return "not_reviewed_call_gate"
    if at(x.get("shortlist") or []):
        return "review_missing"
    if contract_status != "supported":
        return "unsupported_scorer"
    return "not_reviewed_cap" if any(r.get("sub_axis_id") == sid for r in x.get("shortlist") or []) else "not_shortlisted"


def summary(rows: list[tuple[str, str]]) -> dict[str, Any]:
    """rows: (sub_axis, status); every-turn sub-axes are dropped from markers and counted once."""
    keep = [r for r in rows if r[0] not in EVERY_TURN]
    return {"version": VERSION, "markers": len(keep), "duplicate_every_turn_markers_dropped": len(rows) - len(keep), "by_status": dict(Counter(s for _, s in keep))}
