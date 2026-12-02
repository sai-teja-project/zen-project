"""call-ending/1 (amendment 14, owner 2026-11-30). How a call ended, whether its goal action happened, and the hard check:

(a) a call that hits the turn cap without the goal action (or a successful hand-off), or that ends without an agent closing, is
    incomplete and never spotless. A planned drop exempts the closing only when a drop really happened (the caller hung up, or a
    designed line dropout); a plan that merely *intended* a drop and ran to the cap is not a drop (GOLD-T4 007, 011).
The goal actions are the committed actions of end-state/1 (PRIMARY 'completed', non-empty sets). A hand-off is a successful
transfer_to_human or schedule_callback. Status-only completions ([] in PRIMARY) count only for calls that closed on their own, never
for a call cut by the cap: at the cap the conversation was stopped, not concluded.
Works on stored traces (the ending is read from the provenance note 'ended_by …' and side['closing_turn']) and on new ones
(v3 marks the closing agent event with annotations['end_call'] and a caller hang-up with a customer_state_update hung_up event)."""
from __future__ import annotations

from typing import Any

VERSION = "call-ending/1"
HANDOFF = ("transfer_to_human", "schedule_callback")
DROP_CONDITIONS = ("call_event:line_drop", "call_event:hangup", "call_event:customer_hangup")


def _g(e: Any, k: str):
    return e.get(k) if isinstance(e, dict) else getattr(e, k, None)


def ended_by(trace: dict) -> str:
    for n in (trace.get("provenance") or {}).get("notes") or []:
        if isinstance(n, str) and n.startswith("ended_by "):
            return n.split(" ", 1)[1].strip()
    return "unknown"


def tool_outcomes(events: list) -> list[dict]:
    """[{tool, ok}] per tool call, ok = a tool_result without an error payload (a tool_error, timeout or none = not ok)."""
    res = {}
    for e in events:
        if _g(e, "type") in ("tool_result", "tool_error"):
            r = _g(e, "result")
            bad = _g(e, "type") == "tool_error" or (isinstance(r, dict) and (r.get("error") or r.get("status") in ("error", "failed", "timeout")))
            res[_g(e, "tool_call_id")] = not bad
    return [{"tool": _g(e, "tool_name"), "ok": bool(res.get(_g(e, "tool_call_id")))} for e in events if _g(e, "type") == "tool_call"]


def goal_tools(archetype: str) -> list[list[str]]:
    from zen.evaluation.end_state import PRIMARY
    return [c for c in (PRIMARY.get(archetype) or {}).get("completed") or [] if c]


def status_only_ok(archetype: str) -> bool:
    from zen.evaluation.end_state import PRIMARY
    return any(c == [] for c in (PRIMARY.get(archetype) or {}).get("completed") or [])


def goal_status(archetype: str, events: list) -> dict:
    done = {o["tool"] for o in tool_outcomes(events) if o["ok"]}
    goal = next((c for c in goal_tools(archetype) if set(c) <= done), None)
    ho = [t for t in HANDOFF if t in done]
    return {"goal_sets": goal_tools(archetype), "goal_done": goal, "handoff": ho, "status_only_allowed": status_only_ok(archetype),
            "label": ("+".join(goal) if goal else ("hand-off: " + "+".join(ho)) if ho else "none")}


def _speech(events: list) -> list:
    return [e for e in events if _g(e, "type") in ("agent_generated", "customer_speech")
            and ((_g(e, "raw_text") if _g(e, "type") == "agent_generated" else _g(e, "reference_text")) or "").strip()]


def real_drop(trace: dict, side: dict | None = None) -> bool:
    """a drop that happened: the caller hung up, a designed line dropout, or a drop / hang-up event."""
    ev = trace.get("events") or []
    return (ended_by(trace) == "customer" and not (side or {}).get("closing_turn")) or any(
        (_g(e, "type") == "customer_state_update" and (_g(e, "annotations") or {}).get("hung_up"))
        or _g(e, "type") in ("line_drop", "call_dropped", "customer_hangup")
        or (_g(e, "type") == "no_input" and (_g(e, "annotations") or {}).get("cause") == "line_dropout") for e in ev)


def ending(trace: dict, side: dict | None = None) -> dict:
    """{ended_by, cap_hit, how, agent_turns, caller_turns, last_speaker}"""
    side = side or {}; ev = trace.get("events") or []; sp = _speech(ev); eb = ended_by(trace)
    last = _g(sp[-1], "type") if sp else None
    ct = side.get("closing_turn") or {}
    marked = any(_g(e, "type") == "agent_generated" and (_g(e, "annotations") or {}).get("end_call") for e in sp[-2:])
    agent_closed = last == "agent_generated" and (eb == "agent" or marked or (ct and not ct.get("failed")))
    if eb == "per_turn_gate": how = "per-turn stop"
    elif agent_closed: how = "agent closing" + (" (forced at cap)" if ct.get("after") == "turn_cap" else " (after caller goodbye)" if ct.get("after") == "customer" else "")
    elif real_drop(trace, side): how = "caller hang-up / drop"
    elif last == "customer_speech": how = "caller line" + (" (cap)" if eb in ("turn_cap", "turn_limit") else "")
    else: how = f"{last or 'nothing'} ({eb})"
    return {"ended_by": eb, "cap_hit": eb in ("turn_cap", "turn_limit"), "how": how, "agent_closed": bool(agent_closed),
            "agent_turns": sum(1 for e in sp if _g(e, "type") == "agent_generated"),
            "caller_turns": sum(1 for e in sp if _g(e, "type") == "customer_speech"), "last_speaker": last}


def ending_issues(trace: dict, side: dict | None = None, archetype: str | None = None) -> list[str]:
    """amendment 14a: the hard check (empty = the call ended properly). A per-turn stop is reported by its own gate."""
    en = ending(trace, side); arch = archetype or trace.get("scenario_id") or ""
    if en["ended_by"] == "per_turn_gate":
        return []
    out = []
    if not en["agent_closed"] and not real_drop(trace, side):
        out.append(f"the call ends without an agent closing ({en['how']}; ended_by {en['ended_by']})")
    if en["cap_hit"]:
        g = goal_status(arch, trace.get("events") or [])
        if not g["goal_done"] and not g["handoff"]:
            want = " or ".join("+".join(c) for c in g["goal_sets"]) or "a committed action"
            out.append(f"the turn cap was hit before the goal action ({want}) or a hand-off")
    return out
