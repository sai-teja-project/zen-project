"""Candidate interfaces: render agent-visible events into chat messages.

This is the single place that decides what bytes a candidate sees. Every runner (ours, the Zen
Harness export) uses it, so all candidates receive identical input for a checkpoint.

Two versioned styles:
* `llm-interface/v1` (default, used by all frozen benchmarks so far): XML-like `<runtime_event>` user messages;
  an interrupted reply stays in full and is followed by `agent_interrupted delivered_text=...`.
* `convozen-chat/v1` (added 2026-11-17): reproduces the conventions observed in a bounded read-only sample of
  ConvoZen production `chat_history` (723 calls, 10 days): runtime events are plain-English *user* messages,
  an interrupted reply is truncated to what was played plus " ---", call start is a user message after
  `<session_metadata>`. Evidence and caveats: docs/PRODUCTION_CONVENTIONS.md. Pending/late tool results have no
  production evidence and keep the v1 representation.
"""
from __future__ import annotations

import json
from html import escape
from typing import Iterable

from zen.schemas.checkpoint import Message
from zen.schemas.trace import Event

INTERFACE_VERSION = "llm-interface/v1"
CONVOZEN_VERSION = "convozen-chat/v1"
STYLES = (INTERFACE_VERSION, CONVOZEN_VERSION)
# Verbatim production strings (including the original wording of the start message).
PROD_START = "Now Let's start the with the welcome message"
PROD_NO_INPUT = "User didn't respond to the above message"
PROD_INAUDIBLE = "User was not audible due to noisy environment"
PROD_CUT_SUFFIX = " ---"


def _attr(s: str) -> str:
    return escape(s, quote=True)


def runtime_event(kind: str, body: str | None = None, **attrs: object) -> str:
    a = " ".join(f'{k}="{_attr(str(v))}"' for k, v in attrs.items())
    head = f'<runtime_event type="{kind}"' + (f" {a}" if a else "")
    return f"{head}>{body}</runtime_event>" if body is not None else f"{head}/>"


def render(events: Iterable[Event], style: str = INTERFACE_VERSION, *, direction: str | None = None,
           session_metadata: dict | None = None) -> list[Message]:
    if style not in STYLES:
        raise ValueError(f"unknown interface style {style}")
    prod = style == CONVOZEN_VERSION
    msgs: list[Message] = []
    open_calls: dict[str, bool] = {}  # tool_call_id -> already answered (pending counts as answered)
    events = list(events)
    pre = [e for e in events if e.phase == "pre_call" and e.type in ("tool_result", "tool_error")]
    if pre:
        calls = {e.tool_call_id: e for e in events if e.phase == "pre_call" and e.type == "tool_call"}
        ctx = [{"tool": calls[e.tool_call_id].tool_name if e.tool_call_id in calls else e.tool_name,
                "arguments": calls[e.tool_call_id].arguments if e.tool_call_id in calls else {},
                **({"result": e.result} if e.type == "tool_result" else {"error": e.error})} for e in pre]
        if not prod:
            msgs.append(Message(role="user", content=runtime_event("precall_context", json.dumps(ctx, ensure_ascii=False, sort_keys=True))))
    else:
        ctx = []
    if prod:
        meta = dict(session_metadata or {})
        if ctx:
            meta["precall_context"] = ctx
        if direction:
            meta.setdefault("call_direction", direction)
        head = "<session_metadata>" + json.dumps(meta, ensure_ascii=False, sort_keys=True) + "</session_metadata>"
        msgs.append(Message(role="user", content=head + ("\n" + PROD_START if direction == "outbound" else "")))
    for e in events:
        if not e.agent_visible or e.phase == "pre_call":
            continue
        t = e.type
        if t == "stt_final":
            msgs.append(Message(role="user", content=e.text or ""))
        elif t == "agent_generated":
            msgs.append(Message(role="assistant", content=e.raw_text or ""))
        elif t == "tool_call":
            call = {"id": e.tool_call_id, "name": e.tool_name, "arguments": e.arguments or {}}
            last = msgs[-1] if msgs else None
            if last and last.role == "assistant" and not any(m.role == "tool" for m in msgs[msgs.index(last) + 1:]):
                last.tool_calls.append(call)
            else:
                msgs.append(Message(role="assistant", content="", tool_calls=[call]))
            open_calls[e.tool_call_id or ""] = False
        elif t in ("tool_result", "tool_error"):
            payload = {"result": e.result} if t == "tool_result" else {"error": e.error}
            body = json.dumps(payload, ensure_ascii=False, sort_keys=True)
            if open_calls.get(e.tool_call_id or "", False):
                msgs.append(Message(role="user", content=runtime_event("tool_result_late", body, tool_call_id=e.tool_call_id, name=e.tool_name)))
            else:
                msgs.append(Message(role="tool", content=body, tool_call_id=e.tool_call_id, name=e.tool_name))
                open_calls[e.tool_call_id or ""] = True
        elif t == "tool_pending":
            msgs.append(Message(role="tool", content=json.dumps({"status": "pending", "elapsed_ms": e.duration_ms or 0}),
                                tool_call_id=e.tool_call_id, name=e.tool_name))
            open_calls[e.tool_call_id or ""] = True
        elif t == "tts_interrupted":
            if prod:
                tgt = next((m for m in reversed(msgs) if m.role == "assistant" and m.content), None)
                if tgt is not None:
                    tgt.content = (e.delivered_text or "").rstrip() + PROD_CUT_SUFFIX
            else:
                msgs.append(Message(role="user", content=runtime_event("agent_interrupted", delivered_text=e.delivered_text or "")))
        elif t == "no_input":
            msgs.append(Message(role="user", content=PROD_NO_INPUT if prod else runtime_event("no_input", duration_ms=e.duration_ms or 0)))
        elif t == "stt_inaudible":
            msgs.append(Message(role="user", content=PROD_INAUDIBLE if prod else runtime_event("inaudible")))
        # call_started, barge_in, call_ended: no message (barge_in is carried by tts_interrupted)
    return msgs
