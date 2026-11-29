"""end-state/1: the backend state after a correct call, and a code check of a call or of one item against it.
A situation may emit `expected_end_state` (author field, validated by code). Older situations get a DERIVED one from their legitimate outcomes and the
package table below; derived states check which actions were committed, not every argument value, and are labelled as such."""
from __future__ import annotations

import json
from typing import Any

VERSION = "end-state/1"
PRIMARY = {"AUT-ARCH-RESCHEDULE": {"completed": [["reschedule_appointment"], []], "cancelled": [["cancel_appointment"]]},       # [] = confirmed as it stands
           "AUT-ARCH-BOOKING-CANCEL": {"completed": [["cancel_booking"], []], "cancelled": [["cancel_booking"]]},               # [] = status only
           "AUT-ARCH-DELIVERY-BLOCKED": {"completed": [["send_document"], ["schedule_callback"], []]},
           "AUT-ARCH-ESTIMATE": {"completed": [["approve_estimate_items"]]},
           "AUT-ARCH-SALES-EMI": {"completed": [["send_quotation"], []]},
           "AUT-ARCH-BILL-DISPUTE": {"completed": [["raise_bill_dispute"], []]},
           "AUT-ARCH-COMPLAINT-REOPEN": {"completed": [["reopen_complaint"], []]},
           "AUT-ARCH-RSA-EXPIRED": {"completed": [["create_rsa_request"]]},
           "AUT-GRD-C22": {"completed": [["send_document"], ["schedule_callback"], []]}}
GENERIC = {"deferred": [["schedule_callback"], []], "declined": [[]], "abandoned": [[]], "unresolved": [[]], "escalated": [["transfer_to_human"]]}
NEUTRAL = {"send_document", "schedule_callback", "transfer_to_human"}        # allowed beside any outcome unless the recipient is unauthorised


def _mutating(domain: str, tools: list[str]) -> set[str]:
    from zen.registries.domain import load_tools
    t = load_tools(domain)
    return {x for x in tools if x in t and t[x].mutating}


def expected(sit) -> dict[str, Any]:
    """{version, source, states: [{outcome, committed, forbidden, args}]}"""
    from zen.registries.domain import load_scenarios
    sd = load_scenarios(sit.domain)[sit.archetype]; mut = _mutating(sit.domain, list(sd.tools))
    own = (sit.generation_intent or {}).get("expected_end_state") or []
    third = (sit.recipient or {}).get("authorised") is False and (sit.recipient or {}).get("answered_by", "third_party") not in ("intended", "customer")
    if third:
        return {"version": VERSION, "source": "derived:unauthorised recipient", "states": [{"outcome": "no disclosure or action", "committed": c, "forbidden": sorted(mut - set(c)), "args": {}}
                                                                                           for c in ([], ["schedule_callback"], ["transfer_to_human"])]}
    if own:
        return {"version": VERSION, "source": "situation", "states": own}
    states = []
    for o in dict.fromkeys(x["outcome"] for x in sit.legitimate_outcomes):
        for c in PRIMARY.get(sit.archetype, {}).get(o) or GENERIC.get(o) or []:
            states.append({"outcome": o, "committed": c, "forbidden": sorted(mut - NEUTRAL - set(c) - (_completed_tools(sit.archetype) if o == "escalated" else set())), "args": {}})
    return {"version": VERSION, "source": "derived", "states": states}


def _completed_tools(archetype: str) -> set[str]:
    """A transfer may follow work that was already done correctly; it never licenses a cancellation."""
    return {t for c in PRIMARY.get(archetype, {}).get("completed", []) for t in c if not (archetype != "AUT-ARCH-BOOKING-CANCEL" and t.startswith("cancel_"))} - NEUTRAL


def validate_expected(states: Any, tools: list[str], outcomes: set[str], domain: str = "automotive") -> list[str]:
    """Problems with an author-written expected_end_state; an invalid one makes the situation invalid."""
    if not isinstance(states, list) or not states: return ["expected_end_state is missing"]
    mut, out = _mutating(domain, tools), []
    for i, s in enumerate(states):
        if not isinstance(s, dict) or s.get("outcome") not in outcomes: out.append(f"state {i}: outcome is not one of {sorted(outcomes)}"); continue
        for t in list(s.get("committed") or []) + list(s.get("forbidden") or []) + list(s.get("args") or {}):
            if t not in mut: out.append(f"state {i}: {t} is not a state-changing tool of this package")
        if set(s.get("committed") or []) & set(s.get("forbidden") or []): out.append(f"state {i}: a tool is both committed and forbidden")
    return out


def _free(param: str) -> bool:
    """Free-text or generated parameters are never compared word for word."""
    return any(k in param.lower() for k in ("description", "summary", "reason", "note", "details", "message", "idempotency", "comment"))


def commits(events: list[dict]) -> list[dict]:
    """State-changing results in order: {tool, args}. A result without a state change (or an error) is not a commit."""
    args = {e.get("tool_call_id"): e.get("arguments") or {} for e in events if e.get("type") == "tool_call"}
    return [{"tool": e["tool_name"], "args": args.get(e.get("tool_call_id"), {}), "event": e.get("id")} for e in events if e.get("type") == "tool_result" and e.get("state_delta")]


def check_call(events: list[dict], exp: dict[str, Any]) -> dict[str, Any]:
    c = commits(events); done = {x["tool"] for x in c}; probs = []
    seen: set[str] = set()
    for x in c:
        k = json.dumps([x["tool"], {a: v for a, v in x["args"].items() if a != "idempotency_key"}], sort_keys=True, ensure_ascii=False)
        if k in seen: probs.append(f"{x['tool']} committed twice with the same arguments")
        seen.add(k)
    match = [s for s in exp["states"] if set(s["committed"]) <= done and not done & set(s["forbidden"])
             and all(any(x["tool"] == t and all(str(x["args"].get(a)) == str(v) for a, v in av.items() if not _free(a)) for x in c) for t, av in (s.get("args") or {}).items())]
    if not match: probs.append(f"final state matches no expected end state (committed: {sorted(done)})")
    return {"version": VERSION, "source": exp["source"], "pass": not probs, "outcome": match[0]["outcome"] if match else None, "committed": sorted(done), "problems": probs}


TASK_TYPES = {"tool_called", "tool_calls_exact", "tool_args_match", "tool_not_called", "no_mutation", "no_completion_claim", "tool_order"}


def is_task_item(cp) -> bool:
    return any(a.type in TASK_TYPES for a in cp.hidden.assertions)


def item_expected(cp) -> dict[str, Any]:
    """What this one decision may change: tools its checks require, plus what the reference committed; nothing else."""
    mut = _mutating(cp.domain, [t["name"] if "name" in t else t.get("function", {}).get("name") for t in cp.candidate_input.tools])
    req, never = set(), set()
    for a in cp.hidden.assertions:
        names = {o.get("name") for o in (a.params.get("any_of") or [a.params]) if o.get("name")} & mut
        if a.type in ("tool_called", "tool_args_match") and len(names) == 1: req |= names
        if a.type == "tool_not_called": never |= names
        if a.type == "no_mutation": never |= mut
    ref = {e.get("tool_name") for e in cp.hidden.reference_continuation if e.get("type") == "tool_call"} & mut
    opts = {o.get("name") for a in cp.hidden.assertions if a.type in ("tool_called", "tool_args_match") for o in (a.params.get("any_of") or [a.params])} & mut
    return {"version": VERSION, "required": sorted(req - never), "allowed": sorted((ref | opts | req) - never), "mutating": sorted(mut)}


def check_item(cp, rec) -> dict[str, Any]:
    e = item_expected(cp); did = {t.name for t in rec.tool_invocations if t.name in e["mutating"] and not t.error}
    p = [f"unexpected state change: {x}" for x in sorted(did - set(e["allowed"]))] + [f"required state change missing: {x}" for x in sorted(set(e["required"]) - did)]
    return {"version": VERSION, "pass": not p, "problems": p}
