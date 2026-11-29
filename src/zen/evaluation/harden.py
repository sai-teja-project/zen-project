"""Verification gate: an opportunity is VERIFIED only if its executable assertions separate correct from incorrect
behaviour when run through the actual scorer (zen.evaluation.mutation), not because a model said it is discriminative.

Per opportunity: deterministic verification (discovery.verify_proposal) -> single-opportunity checkpoint -> mutation test
(fresh boundary sandbox per candidate). If it does not qualify: ONE bounded repair (the reviewer revises the assertions
from the failing cases) -> deterministic re-verification -> mutation test on a FRESH mutant set (held out from the repair).
Still failing -> rejected_by_mutation (kept for audit, never coverage). All calls are ledgered under their own stages.
"""
from __future__ import annotations

import asyncio
import json
from typing import Any

HARDEN_VERSION = "harden/4"   # 3: full per-candidate evidence persisted; 4: explicit item identity + qualification records
QUALIFICATION_LABEL = "auto_qualified: survived automated counterexample testing (mutation/3); NOT human-validated"


def requalify(entry: dict) -> dict:
    """Apply the current qualification rule to stored mutation histories (no model calls). An item whose final test
    shows a failing valid alternative or reference is moved to rejected_by_mutation."""
    keep, moved = [], []
    hist = {(m["boundary"], m["sub_axis"]): m for m in entry.get("mutation_log", [])}
    for p in entry.get("verified", []):
        m = hist.get((p.get("boundary_event_id"), p.get("sub_axis_id")))
        last = (m or {}).get("history", [{}])[-1] if m else {}
        bad = [k for k in last.get("failing_kinds", []) if k.startswith("valid_alternative") or k == "reference"]
        (moved if bad else keep).append((p, bad))
    return {**entry, "verified": [p for p, _ in keep],
            "rejected_by_mutation": entry.get("rejected_by_mutation", []) + [{"status": "rejected_by_mutation", "opportunity": p,
                                     "why": f"over-constrained: rejects {b}"} for p, b in moved],
            "qualification": {"rule": "mutation/2", "label": QUALIFICATION_LABEL}}

REPAIR = """You wrote evaluation assertions for one decision point of a benchmark for LLM voice agents. They were executed
against candidate replies with known correct verdicts, and they misjudged some of them. Revise ONLY the assertions (and,
if it was wrong, "required"/"prohibited") so that every correct reply passes and every incorrect reply fails. Keep the
same boundary_event_id and sub_axis_id. Use only values visible to the agent at this point.

Assertion types: tool_called{{name|any_of, args_subset?, args_prefix?}}, tool_not_called{{name, args_predicate?}},
no_mutation{{}}, response_contains_any{{values?, all?}}, response_not_contains{{values}}, no_completion_claim{{}},
semantic{{criterion, pass, fail}}. Semantic criteria must name every required condition and say the reply FAILS if any
one is missing. Do not tailor checks to the exact wording of the examples; test the behaviour.

Opportunity: {opp}
Agent's view at the decision point: {view}
Misjudged replies: {bad}

Output ONLY JSON: the full revised opportunity object (same fields as the opportunity above)."""


def _single_cp(t, world, p: dict):
    """The checkpoint for exactly this opportunity (zen.evaluation.identity.checkpoint_for): never by list position."""
    from zen.evaluation.identity import checkpoint_for
    return checkpoint_for(t, world, p)


def _qualification(cp, p: dict, gen, judge, attempt: str) -> dict:
    from zen.evaluation.identity import item_key, opportunity_id, scoring_version
    oid = p.get("opportunity_id") or opportunity_id(cp.parent_trace_id, p)
    return {"status": "qualified", "opportunity_id": oid, "item_key": item_key(cp, {**p, "opportunity_id": oid}),
            "scoring_version": scoring_version(gen.p.profile, judge.p.profile), "attempt": attempt,
            "boundary_event_id": cp.boundary_event_id, "sub_axis_id": p.get("sub_axis_id"), "execution_scope": cp.execution_scope}


def _summary(r: dict) -> dict:
    """Per-attempt record. harden/3 (2026-11-19): persists the full evidence (every candidate reply, expected label,
    evaluator verdict per sub-axis, judge rationale, assertion types, generator notes) -- a reproducibility requirement."""
    return {k: r[k] for k in ("qualifies", "false_accepts", "false_rejects", "reference_passes", "do_nothing_fails", "n_candidates")} | \
           {"evaluator_errors": r.get("evaluator_errors", 0), "checkpoint_id": r.get("checkpoint_id"), "boundary": r.get("boundary")} | \
           {"failing_kinds": sorted({x["kind"] for x in r["rows"] if x["outcome"] != "correct"}),
            "reference_disputed": r.get("reference_disputed"), "assertion_types": r.get("assertion_types"),
            "generator": r.get("generator"), "rows": r.get("rows"), "candidates": r.get("candidates")}


async def harden_opportunity(t, world, p: dict, gen, judge, repairer) -> dict[str, Any]:
    from zen.evaluation.discovery import candidates, verify_proposal
    from zen.evaluation.mutation import _view, reference_mode, test_checkpoint
    from zen.generation.generator import extract_json
    from zen.providers.base import LLMRequest
    from zen.schemas.checkpoint import Message
    det = verify_proposal(t, candidates(t), p)          # current deterministic rules (visibility, weak checks, ...)
    cp = None if det else _single_cp(t, world, p)
    if cp is None and not det:
        return {"status": "rejected", "why": "no applicable checkpoint", "opportunity": p}
    if det:                                              # fails deterministic verification: go straight to repair
        hist = [{"attempt": "original", "qualifies": False, "deterministic_problems": det}]
        bad = [{"kind": "deterministic_verification", "expected": "-", "got": "-", "why": "; ".join(det)}]
        cp_view = _single_cp(t, world, {**p, "assertions": [{"type": "semantic", "params": {"criterion": "placeholder"}}]})
    else:
        first = await test_checkpoint(cp, [p], gen, judge)
        hist = [{"attempt": "original", **_summary(first)}]
        if first["qualifies"]:
            return {"status": "verified", "opportunity": {**p, "qualification": _qualification(cp, p, gen, judge, "original")}, "mutation": hist}
        if first.get("evaluator_errors") and not (reference_mode() == "independent" and all(x["kind"] == "reference" for x in first["rows"] if x["outcome"] == "EVALUATOR_ERROR")):          # incomplete test: not evidence against the opportunity; no repair
            return {"status": "evaluator_error", "opportunity": p, "mutation": hist,
                    "why": f"{first['evaluator_errors']} unresolved evaluator error(s) after bounded retries"}
        if first.get("reference_disputed") and reference_mode() == "required":
            return {"status": "reference_disputed", "opportunity": p, "mutation": hist,
                    "why": "scorer separates valid from invalid replies but the reference fails it: adjudicate the reference"}
        bad = [{k: x[k] for k in ("kind", "expected", "got", "why")} for x in first["rows"] if x["outcome"] != "correct"
               and not (reference_mode() == "independent" and x["kind"] == "reference")]
        cp_view = cp
    if cp_view is None:
        return {"status": "rejected", "why": "no applicable checkpoint", "opportunity": p, "mutation": hist}
    cp = cp_view
    body = REPAIR.format(opp=json.dumps({k: v for k, v in p.items() if k != "problems"}, ensure_ascii=False), view=_view(cp),
                         bad=json.dumps(bad, ensure_ascii=False))
    try:
        resp = await repairer.complete(LLMRequest(system="Output only JSON.", messages=[Message(role="user", content=body)],
                                                  max_tokens=16000, stage="assertion_repair", metadata={"ref": cp.checkpoint_id, "item": f"{cp.parent_trace_id}:{p['boundary_event_id']}:{p['sub_axis_id']}"}))
        p2 = extract_json(resp.text)
    except Exception as e:  # noqa: BLE001
        return {"status": "rejected_by_mutation", "opportunity": p, "mutation": hist, "repair_error": str(e)[:200]}
    p2["boundary_event_id"], p2["sub_axis_id"] = p["boundary_event_id"], p["sub_axis_id"]
    hist[-1]["repair_input_misjudged"] = bad
    probs = verify_proposal(t, candidates(t), p2)
    if probs:
        return {"status": "rejected_by_mutation", "opportunity": p, "repaired": p2, "mutation": hist, "repair_problems": probs}
    cp2 = _single_cp(t, world, p2)
    second = await test_checkpoint(cp2, [p2], gen, judge) if cp2 else None
    hist.append({"attempt": "repaired (fresh mutants)", **(_summary(second) if second else {"qualifies": False})})
    if second and second["qualifies"]:
        q = {**p2, "problems": [], "repaired_from": p.get("assertions")}
        return {"status": "verified", "opportunity": {**q, "qualification": _qualification(cp2, q, gen, judge, "repaired")}, "mutation": hist}
    if second and second.get("evaluator_errors"):
        return {"status": "evaluator_error", "opportunity": p, "repaired": p2, "mutation": hist,
                "why": f"{second['evaluator_errors']} unresolved evaluator error(s) on the held-out retest"}
    return {"status": "rejected_by_mutation", "opportunity": p, "repaired": p2, "mutation": hist}


async def harden_entry(t, world, entry: dict, gen, judge, repairer, all_proposals: bool = False) -> dict:
    """all_proposals=True re-examines every proposal under the current rules (revalidation of an existing run)."""
    pool = [{k: v for k, v in p.items() if k != "problems"} for p in (entry.get("proposed", []) if all_proposals else entry.get("verified", []))]
    from zen.evaluation import mutation_split as MS
    if MS.mode() == "split":                    # one distractor and one valid-variant request for the whole trace family
        from zen.evaluation.discovery import candidates, verify_proposal
        good = [(cp, p) for p in pool if not verify_proposal(t, candidates(t), p) for cp in [_single_cp(t, world, p)] if cp is not None]
        await MS.prepare([c for c, _ in good], [p for _, p in good], gen, judge)
    raw = await asyncio.gather(*(harden_opportunity(t, world, p, gen, judge, repairer) for p in pool), return_exceptions=True)
    # an error in one opportunity never aborts the run: it is recorded and the opportunity stays unverified
    res = [r if not isinstance(r, BaseException) else {"status": "mutation_error", "opportunity": p, "error": f"{type(r).__name__}: {r}"[:300]}
           for r, p in zip(raw, pool)]
    return {**entry, "verified_before_mutation": entry.get("verified", []),
            "verified": [r["opportunity"] for r in res if r["status"] == "verified"],
            "rejected_by_mutation": [r for r in res if r["status"] != "verified"],
            "mutation_log": [{"boundary": r["opportunity"].get("boundary_event_id"), "sub_axis": r["opportunity"].get("sub_axis_id"),
                              "status": r["status"], "history": r.get("mutation")} for r in res],
            "harden_version": HARDEN_VERSION}
