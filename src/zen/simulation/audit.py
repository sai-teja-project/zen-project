"""POC integrity audits (2026-11-20): fail-closed benchmark eligibility and served-model identity checks."""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable

import yaml


class EligibilityError(RuntimeError):
    pass


def eligible(items: Iterable[dict[str, Any]], source_of: dict[str, str], quarantined: set[str],
             excluded: dict[str, str] | None = None) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """FAIL CLOSED. Every item must map (by its content-bound item_key) to exactly one source record; an unmapped item
    raises instead of passing. Items from quarantined sources, or explicitly excluded keys, are returned as exclusions."""
    keep, drop = [], []
    excluded = excluded or {}
    for c in items:
        k = ((c.get("hidden") or {}).get("qualification") or {}).get("item_key")
        if not k:
            raise EligibilityError(f"item {c.get('checkpoint_id')} has no qualification item_key")
        src = source_of.get(k)
        if src is None:
            raise EligibilityError(f"item {k} has no source record mapping")
        if src in quarantined:
            drop.append({"item_key": k, "source": src, "reason": "source trace quarantined"})
        elif k in excluded:
            drop.append({"item_key": k, "source": src, "reason": excluded[k]})
        else:
            keep.append(c)
    return keep, drop


def configured_models(path: Path | None = None) -> dict[str, str]:
    from zen.paths import PROMPTS
    p = path or PROMPTS.parent / "configs/providers/profiles.yaml"
    d = yaml.safe_load(p.read_text())
    profs = d.get("profiles", d)
    return {k: v.get("model") for k, v in profs.items() if isinstance(v, dict) and v.get("model")}


def identity_audit(ledgers: Iterable[Path], expected: dict[str, str] | None = None) -> dict[str, Any]:
    """Served model per profile across ledgers. A profile served by more than one model, or by a model other than its
    configured one, is flagged: results attributed to that profile are not attributable to a single model."""
    expected = expected or configured_models()
    served: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for p in ledgers:
        for line in Path(p).read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                served[r.get("profile") or "?"][r.get("model") or "?"] += 1
    flags = []
    for prof, ms in served.items():
        exp = expected.get(prof)
        other = {m: n for m, n in ms.items() if exp and m != exp and not m.startswith(exp) and not exp.startswith(m)}
        if len(ms) > 1 or other:
            flags.append({"profile": prof, "expected": exp, "served": dict(ms), "unexpected": other})
    return {"served": {k: dict(v) for k, v in served.items()}, "flags": flags, "ok": not flags}


BLOCKING_SEMANTIC = {"illegitimate_inference", "unmotivated_turn", "information_leak", "unauthorized_action", "fabrication"}


def trace_gate(rec: dict[str, Any], agent_view: dict[str, Any] | None = None) -> dict[str, Any]:
    """Source-trace eligibility (2026-11-20, Q1 correction). Structural validity is NOT sufficient: a trace is eligible
    only if (a) the CURRENT validator reports no errors (re-run, not the stored result), and (b) the semantic review
    reports no defect in a blocking category. Semantic defects make the trace 'pending_review' (excluded, not deleted)."""
    from zen.schemas.trace import Trace
    from zen.simulation.situation import build, load, situations_dir
    from zen.validation.validators import validate_trace
    if not (rec.get("trace") or {}).get("events"):
        return {"eligible": False, "status": "no_conversation", "reasons": ["no conversation"]}
    t = Trace.model_validate(rec["trace"]); w = build(load(situations_dir() / f"{rec['situation_id']}.yaml"))
    from zen.registries.domain import load_tools
    tools = load_tools(t.domain); ev = {e.id: e for e in t.events}
    errs = sorted({e.code for e in validate_trace(t, w).errors
                   # known engine labelling artifact (amended 2026-11-19): a READ-ONLY prefetch labelled in_call is not a
                   # lifecycle defect; any mutating call here is still an error (also caught by authorization checks)
                   if not (e.code == "lifecycle_mid_call_start" and e.event_id in ev and tools.get(ev[e.event_id].tool_name or "")
                           and not tools[ev[e.event_id].tool_name].mutating)})
    sem = ((rec.get("validation") or {}).get("semantic_review") or {})
    defects = [f for f in sem.get("findings") or [] if f.get("kind") == "defect" and f.get("category") in BLOCKING_SEMANTIC]
    av = agent_view or rec.get("agent_view") or {}
    _inj = {d.get("event") for d in rec.get("runtime_decisions") or [] if d.get("kind") == "scripted_trigger"} | {x for d in rec.get("runtime_decisions") or [] if d.get("kind") == "scripted_trigger" for x in d.get("received") or []}
    defects = [f for f in defects if not (f.get("category") == "unmotivated_turn" and f.get("event_id") in _inj)]      # owner 2026-11-24: an injected line is not the caller model's turn
    avd = [f"agent_view:customer_fact@{f.get('event_id')}" for f in av.get("customer_fact_defects") or []]
    from zen.validation.recipient import check as _recipient_check      # recipient-disclosure/1 (2026-11-22)
    _sit = load(situations_dir() / f"{rec['situation_id']}.yaml")
    _rc = _recipient_check(t, _sit.recipient, _sit.direction or w.scenario.direction)
    errs = errs + sorted({f"recipient_{f['code']}" for f in _rc.get("errors") or []})
    from zen.simulation.situation import branch_action_findings          # composition branch (Option A, 2026-11-22)
    errs = errs + sorted({f["code"] for f in branch_action_findings(t, _sit)})
    from zen.validation.record_claims import unbacked_claims             # record-claims/1 (metadata v2, 2026-11-22)
    errs = errs + sorted({f["code"] for f in unbacked_claims(t.events, t.domain)})
    reasons = [f"validator:{c}" for c in errs] + [f"semantic:{f['category']}@{f.get('event_id')}" for f in defects] + avd
    status = "eligible" if not reasons else ("invalid" if errs else "pending_review")
    if rec.get("method") == "A" and not av:
        # single-author traces require the agent-view provenance check (fail closed when it has not been run)
        reasons.append("agent_view:not_run"); status = "pending_review" if status == "eligible" else status
    return {"eligible": not reasons, "status": status, "reasons": reasons, "agent_view_checked": bool(av)}


def eligibility_record(rec: dict[str, Any], agent_view: dict[str, Any] | None = None, code_commit: str = "") -> dict[str, Any]:
    """Single authoritative eligibility label (eligibility/1, 2026-11-22). Cause addressed: the review page re-gated calls
    with the CURRENT validators while the record kept the generation-time verdict, so two different labels for the same
    call were shown in different places. Every review surface must display THIS record: the authoritative verdict (current
    validators + stored agent-view), the generation-time verdict, and whether they differ (with the codes)."""
    g = trace_gate(rec, agent_view)
    gen_errs = sorted((rec.get("validation") or {}).get("errors") or [])
    cur_errs = sorted(x.split(":", 1)[1] for x in g["reasons"] if x.startswith("validator:"))
    return {"version": "eligibility/1", "trace_id": (rec.get("trace") or {}).get("trace_id"), "eligible": g["eligible"],
            "status": g["status"], "reasons": g["reasons"], "agent_view_checked": g.get("agent_view_checked", False),
            "at_generation": {"validator_errors": gen_errs}, "validator_code_commit": code_commit,
            "differs_from_generation": sorted(set(gen_errs) ^ {c for c in cur_errs if not c.startswith("recipient_")}),
            "authoritative": "current validators at validator_code_commit + stored agent-view findings",
            "provenance_shadow": _provenance_shadow(rec)}


def _provenance_shadow(rec: dict[str, Any]) -> dict[str, Any] | None:
    """behaviour-contracts/1 tool-argument provenance in SHADOW mode: recorded next to the verdict, never part of it."""
    try:
        from zen.evaluation.behaviour_contracts import provenance_report
        p = provenance_report(rec)
        return {"version": p["version"], "mode": "shadow", "counts": p["counts"],
                "unsupported": [{k: a[k] for k in ("event", "tool", "argument", "tier")} for a in p["unsupported"]]}
    except Exception as e:  # noqa: BLE001  diagnostic only: a failure is recorded, never affects eligibility
        return {"mode": "shadow", "error": f"{type(e).__name__}: {e}"[:200]}


# ---------------------------------------------------------------------------------------------------------------------
# segment-gate/1 (2026-11-24). Pure function over trace_gate reasons. Integrity defects reject the call; agent failures only bound
# which decisions stay assessable: a decision BEFORE the failing event is unaffected, and the failing decision itself is a valid opportunity
# (the model under test replaces it). Later prefixes contain an uncorrected false statement: quarantined, never silently exported.
PARTICIPANT_VALIDATOR = ("unbacked_record_claim", "ungrounded_number", "ungrounded_time", "ungrounded_weekday", "unbacked_completion_claim", "redundant_lookup")
PARTICIPANT_SEMANTIC = ("fabrication", "unauthorized_action")


def segment_gate(gate: dict[str, Any], order: list[str], located: dict[str, list[str]], agent_events: set[str] | None = None) -> dict[str, Any]:
    """order: event ids in time order; located: {validator code: [event ids]}; agent_events: ids of events the AGENT produced.
    Anything not located on an agent event stays an integrity defect (fail closed)."""
    integrity, first = [], None
    for r in gate.get("reasons") or []:
        kind, _, rest = r.partition(":"); code, _, at = rest.partition("@")
        ids = [at] if at else list(located.get(code) or [])
        part = (kind == "validator" and code in PARTICIPANT_VALIDATOR) or (kind == "semantic" and code in PARTICIPANT_SEMANTIC) or (kind == "conformance" and code == "tts_ascii_digits")
        if not part or not ids or any(i not in order for i in ids) or (agent_events is not None and any(i not in agent_events for i in ids)):
            integrity.append(r); continue
        import os
        if kind != "conformance" or os.environ.get("ZEN_PREFIX_CLEAN", "0") == "1":      # default: a spoken-format slip does not corrupt later prefixes
            k = min(order.index(i) for i in ids); first = k if first is None else min(first, k)
    return {"version": "segment-gate/1", "call_eligible": not integrity, "integrity_defects": integrity,
            "quarantine_from": order[first] if first is not None else None}


def segment_allows(seg: dict[str, Any], order: list[str], boundary: str) -> bool:
    """Boundary before the first failing event: the failing decision follows its own boundary, so it stays assessable."""
    q = seg.get("quarantine_from")
    return bool(seg.get("call_eligible")) and boundary in order and (q is None or order.index(boundary) < order.index(q))
