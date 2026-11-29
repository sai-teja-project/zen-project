"""Reference-agent pre-commit self-check (self-check/1, 2026-11-22). GENERATION-ONLY.

Cause addressed: the reference agent's integrity defects were found only AFTER the call (fresh-hi-r3: callback booked AT
19:00 for "after 7"; Q-runs: ungrounded days, identifiers, free-text motives). A good human agent checks before acting.
Before a prospective step takes effect (a tool call is executed or speech is played), the SAME deterministic validators
that gate the trace are run on the trace-so-far plus the prospective events. If the step introduces a new error, the
reference agent gets the finding back once and decides again (it may keep its step; nothing is rewritten). The second
attempt stands whatever it is: the trace gate still fails closed afterwards. Every check, finding and retry is recorded
in the simulation record (never in the canonical trace, never in candidate input).
Checks (agent-decidable only): number grounding, world claims (weekdays, identifiers), time claims, temporal constraints
(after/before), free-text grounding of mutating-tool arguments, consent, reference policy."""
from __future__ import annotations

import copy
from typing import Any

VERSION = "self-check/1"
CHECKS = ("check_number_grounding", "check_world_claims", "check_time_claims", "check_temporal_constraints",
          "check_free_text_grounding", "check_consent", "check_policy")


class _R:
    def __init__(self):
        self.errors: list[tuple[str, str, str]] = []

    def err(self, code, msg, event_id=None):
        self.errors.append((code, msg, event_id))

    def warn(self, *a, **k):
        pass


def _run(trace) -> list[tuple[str, str, str]]:
    from zen.validation import validators as V
    from zen.validation import grounding as Gr
    from zen.validation.consent import check_consent
    r = _R()
    for name in CHECKS:
        fn = getattr(V, name, None) or getattr(Gr, name, None) or (check_consent if name == "check_consent" else None)
        if fn is None:
            continue
        try:
            fn(trace, r)
        except Exception:  # noqa: BLE001  a check that cannot run on a partial trace is skipped (recorded upstream)
            continue
    return r.errors


def findings(world, sit, rt, prospective: list[dict[str, Any]]) -> list[dict[str, str]]:
    """New validator errors that the prospective events (dicts of Event fields) would introduce."""
    from zen.schemas.trace import Event, Trace, TraceProvenance
    base = list(rt.events)
    extra = []
    for i, p in enumerate(prospective):
        extra.append(Event(id=f"E{len(base) + i + 1}", seq=len(base) + i, timestamp_ms=rt.clock, **p))

    def mk(events):
        return Trace.model_construct(trace_id="SELFCHECK", family_id="x", scenario_id=sit.archetype, domain=sit.domain,
                                     language=sit.language, mode="naturalistic", agent_system_prompt=world.agent_system_prompt,
                                     tools=world.scenario.tools, initial_state=world.initial_state, fault_plan=[], events=events,
                                     final_state={}, terminal_state="unresolved", observed={}, intended_complexity=None,
                                     opportunities=[], provenance=TraceProvenance.model_construct(notes=[]))
    before = {(c, e) for c, _, e in _run(mk(copy.copy(base)))}
    new_ids = {x.id for x in extra}
    return [{"code": c, "message": m, "event_id": e} for c, m, e in _run(mk(base + extra))
            if e in new_ids and (c, e) not in before]


TRANSIENT = {"TIMEOUT", "UNAVAILABLE", "RATE_LIMITED", "BACKEND_TIMEOUT", "SERVICE_UNAVAILABLE"}


def _canon_args(args: dict) -> str:
    import json as _j
    import re as _re
    return _j.dumps({k: _re.sub(r"[^A-Z0-9]", "", str(v).upper()) for k, v in sorted((args or {}).items()) if "idempotency" not in k})


def record_claims(rt, prospective: list[dict[str, Any]], domain: str = "automotive") -> list[dict[str, str]]:
    """record-claims/1: a spoken 'noted / recorded / updated' with no committed write since the last agent turn."""
    from zen.validation.record_claims import unbacked_claims
    speech = [p.get("raw_text") for p in prospective if p.get("type") == "agent_generated"]
    if not speech:
        return []
    f = unbacked_claims(rt.events, domain, speech[0])
    return [{**x, "message": x["message"] + "; only say it is recorded if a tool actually recorded it, otherwise say what "
             "will or can happen"} for x in f if x["event_id"] == "pending"]


def redundant_lookups(rt, prospective: list[dict[str, Any]], domain: str = "automotive") -> list[dict[str, str]]:
    """lookup-redundancy/1 (2026-11-22): a READ-ONLY call whose arguments equal (canonically) an earlier call of the same
    tool that already returned, with no business-state change since and no transient failure, adds no evidence. Cause:
    final-hi-20261122 repeated identical/near-identical lookups 15 times (same NOT_FOUND re-tried, the same reference
    re-checked after the caller merely repeated it). A retry after a transient error, or with different (canonical)
    arguments, is legitimate and never flagged; mutating calls are governed by idempotency, not by this check."""
    from zen.registries.domain import load_tools
    tools = load_tools(domain)
    out = []
    prior = {}
    for e in rt.events:
        if e.type == "tool_call":
            prior[e.tool_call_id] = e
    results = {e.tool_call_id: e for e in rt.events if e.type in ("tool_result", "tool_error")}
    changed_after = max((e.seq for e in rt.events if e.type == "tool_result" and getattr(tools.get(e.tool_name or ""), "mutating", False)), default=-1)
    for p in prospective:
        if p.get("type") != "tool_call" or getattr(tools.get(p["tool_name"]), "mutating", True):
            continue
        key = _canon_args(p.get("arguments") or {})
        for cid, c in prior.items():
            if c.tool_name != p["tool_name"] or _canon_args(c.arguments or {}) != key or cid not in results:
                continue
            res = results[cid]
            code = ((res.error or {}).get("code") if isinstance(res.error, dict) else None) if res.type == "tool_error" else None
            if code in TRANSIENT or res.seq < changed_after:
                continue
            what = f"returned {code}" if code else "already returned a result"
            out.append({"code": "redundant_lookup", "event_id": "pending",
                        "message": f"{p['tool_name']} with these arguments {what} at {res.id} and nothing has changed since; "
                                   f"use that result, ask the caller for different details, or explain what you can do instead"})
            break
    return out


def feedback(found: list[dict[str, str]]) -> str:
    lines = "\n".join(f"- {f['code']}: {f['message']}" for f in found)
    return ("\n\nSELF-CHECK before this step takes effect (your own check, as a careful agent would make): the step you were "
            f"about to take conflicts with what is on record:\n{lines}\nDecide again. If the caller's words or the records "
            "do not support it, change it, ask, or say what you can actually do. If you are sure it is right, you may keep it.")


async def semantic_findings(world, rt, prospective: list[dict[str, Any]], verifier, ref: str = "",
                            store: dict | None = None) -> list[dict[str, str]]:
    """Agent-view check of the prospective step (same verifier and same blocking kind as the post-call gate: unsupported
    CUSTOMER facts, e.g. attributing an intention the customer never expressed). No verifier -> no semantic check."""
    import os
    if verifier is None or not prospective or os.environ.get("ZEN_LIVE_VIEW_CHECK", "1") == "0":      # 0 = one agent-view check per call, after generation
        return []
    from zen.schemas.trace import Event
    from zen.validation.agent_view import describe, verify_step
    out = []
    for i, p in enumerate(prospective):
        e = Event(id=f"E{len(rt.events) + i + 1}", seq=len(rt.events) + i, timestamp_ms=rt.clock, **p)
        un = await verify_step(world.agent_system_prompt, list(rt.events), describe(e), verifier, ref=ref, store=store)
        for u in un or []:
            if u.get("kind") == "customer_fact":
                out.append({"code": "unsupported_customer_fact", "message": f"{u.get('element')}: {u.get('why')}", "event_id": e.id})
    return out
