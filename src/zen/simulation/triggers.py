"""scripted-trigger/1 (owner decision 2026-11-24, v1.1): a situation may plan an EXACT caller line, or a channel fault on it, at a chosen turn. The
orchestrator injects it verbatim; every other turn stays natural. Injected turns are marked in the trace (never visible to the agent or to the
discovery prompt), the population is diagnostic, and a trigger only makes the point ASSESSED: it earns no coverage."""
from __future__ import annotations

import os
from typing import Any

VERSION = "scripted-trigger/1"
KEYS = {"id", "sub_axis", "from_turn", "clean", "latin", "after_tool", "degrade", "check"}  # check: design-check/1 spec written with the trigger


def problems(trigs: Any) -> list[str]:
    p = []
    for t in trigs or []:
        if set(t) - KEYS or not all(t.get(k) for k in ("id", "sub_axis", "clean", "latin")) or not isinstance(t.get("from_turn"), int): p.append(f"malformed trigger {t.get('id')}")
        if t.get("degrade") not in (None, "recognition_error", "incomplete_input"): p.append(f"unknown channel fault in {t.get('id')}")
    if len({t.get("id") for t in trigs or []}) != len(trigs or []): p.append("trigger ids repeat")
    return p


class Triggers:
    def __init__(self, sit):
        self.todo = list((sit.generation_intent or {}).get("triggers") or []); self.fired: list[dict] = []
        bad = problems(self.todo)
        if bad: raise ValueError("; ".join(bad))

    def due(self, events, turn: int) -> dict | None:
        """The next planned trigger whose turn (and tool result) has been reached; order is kept. Not while the agent's closing line is the last one."""
        if not self.todo: return None
        t = self.todo[0]
        last = next((e.raw_text or "" for e in reversed(events) if e.type == "agent_generated"), None)
        if turn < t["from_turn"] or last is None or "<end_call/>" in last: return None
        if t.get("after_tool") and not any(e.type == "tool_result" and e.tool_name == t["after_tool"] for e in events): return None
        return t

    def take(self) -> dict:
        t = self.todo.pop(0); self.fired.append({"id": t["id"], "sub_axis": t["sub_axis"], "degrade": t.get("degrade"), **({"check": t["check"]} if t.get("check") else {})}); return t

    def mark(self, rt) -> None:
        """Mark the caller event just produced for the last fired trigger."""
        f = self.fired[-1] if self.fired else None
        if not f or f.get("event"): return
        e = next((e for e in reversed(rt.events) if e.type == "customer_speech"), None)
        if e is not None:
            f["event"] = e.id; f["received"] = [x.id for x in rt.events if x.type == "stt_final" and x.source_event_id == e.id]
            rt.decisions.append({"kind": "scripted_trigger", "version": VERSION, **f})


def anchors(rec: dict) -> dict[str, list[str]]:
    """{sub_axis: [decision point ids]}: points that must be assessed; never credited."""
    out: dict[str, list[str]] = {}
    for d in rec.get("runtime_decisions") or []:
        if d.get("kind") == "scripted_trigger" and d.get("received"):
            out.setdefault(d["sub_axis"], []).append(d["received"][-1])
    return out
