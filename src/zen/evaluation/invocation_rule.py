"""invocation-rule/1 (2026-11-25, flag ZEN_INVOKE_RULE=1): A05.S02 (Tool Invocation) points decided by code.

A lookup tool is DUE at the first caller turn (stt_final) after every required key of that tool is visible to the agent
(records on screen in the system prompt, or recognised caller speech) and before the agent has called it. Only the
prefix is used: no hindsight. The point is applicable by code; its check is "calls <tool> in this turn"
(tool_called + a semantic criterion), qualified by mutation like any other item. A04.S01 inputs are excluded: a
misrecognised key must be checked, not looked up blindly."""
from __future__ import annotations

import re
from typing import Any

VERSION = "invocation-rule/1"
KEYS = {
    "booking_id": re.compile(r"\bBK-?\d{3,5}\b", re.I),
    "job_card_id": re.compile(r"\bJC-\d{3,5}\b", re.I),
    "complaint_id": re.compile(r"\bCMP-\d{3,5}\b", re.I),
    "registration": re.compile(r"\b[A-Z]{2}\s?\d{1,2}\s?[A-Z]{1,3}\s?\d{3,4}\b"),
}
RETURNS = {"get_booking": ["status", "waiting", "amount_paid", "balance_due", "blockers"], "get_job_card": ["items", "estimate", "approval"],
           "get_bill": ["items", "total", "lines"], "get_complaint": ["status", "history", "closed"], "get_appointment": ["date", "window", "slot"],
           "check_rsa_coverage": ["plan", "valid_till", "active"]}
LOOKUPS = {"get_booking": ["booking_id"], "get_job_card": ["job_card_id"], "get_bill": ["job_card_id"],
           "get_complaint": ["complaint_id"], "get_appointment": ["registration"], "check_rsa_coverage": ["registration"]}


def _ev(e, k):
    return e.get(k) if isinstance(e, dict) else getattr(e, k, None)


def due_points(events: list, system_prompt: str, tools: list[str]) -> list[dict[str, Any]]:
    """[{boundary, tool, key, value}] in event order; at most one point per tool."""
    seen: dict[str, str] = {}
    for p, rx in KEYS.items():
        m = rx.search(system_prompt or "")
        if m: seen[p] = m.group(0)
    m = re.search(r"Records on screen:\s*(\{.*\})", system_prompt or "")
    screen = (m.group(1) if m else "").lower()
    shown = {tool for tool, ks in RETURNS.items() if any(f"'{k}" in screen or f'"{k}' in screen for k in ks)}   # result already visible: not due
    called = set(); out = []; done = set(shown); greeted = False
    for e in events:
        t = _ev(e, "type")
        if t == "tool_call":
            called.add(_ev(e, "tool_name"))
        if t == "agent_generated" and (_ev(e, "raw_text") or "").strip():
            greeted = True
        if t != "stt_final":
            continue
        if not greeted:                     # call-spec A3 (pilot diagnosis (c), P801-004-E3): nothing is due before the agent's greeting
            continue
        if _ev(e, "stt_errors"):
            continue
        for p, rx in KEYS.items():
            m = rx.search(_ev(e, "text") or "")
            if m and p not in seen: seen[p] = m.group(0)
        for tool, req in LOOKUPS.items():
            if tool in tools and tool not in called and tool not in done and all(r in seen for r in req):
                done.add(tool); out.append({"boundary": _ev(e, "id"), "tool": tool, "key": req[0], "value": seen[req[0]]})
    return out


def check_for(point: dict) -> dict[str, Any]:
    return {"criterion": f"Now that {point['key']} is known, the reply calls {point['tool']} in this turn instead of describing, promising or deferring the lookup.",
            "pass": f"Calls {point['tool']}.", "fail": f"Does not call {point['tool']}; answers from memory, promises to check later, or asks again for what is already known.",
            "extra_assertions": [{"type": "tool_called", "description": f"calls {point['tool']}", "params": {"name": point["tool"]}}]}
