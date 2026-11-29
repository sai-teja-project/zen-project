"""branch/1 (2026-11-25): fork a stored call at an agent turn, plant one scripted trigger as the caller's next line, and generate
a few more turns. The prefix costs no model call: its events are copied, the signed tool history is re-executed in a fresh
sandbox (every observation must equal the stored one, else the fork is refused) and the caller's memory is rebuilt from what
the caller heard and said. The branch is a NEW call with its own trace id (`<source>-B<n>`), population diagnostic, origin
scripted at the trigger. The stored source call is never modified.

The trigger line and its check are written together by an engine-side designer (trigger-designer/1, an API model), never by
Claude Code: the designer sees the agent-visible prefix and the target sub-axis's design, and returns the caller's exact line
(clean Devanagari + Latin as spoken) and the check spec the item will be graded by (design-check/1, linted by check-lint/1)."""
from __future__ import annotations

import json
from typing import Any

VERSION = "branch/1"
DESIGNER_VERSION = "trigger-designer/1"


class ForkRefused(RuntimeError):
    pass


def fork_points(events: list[dict], min_turn: int = 2) -> list[str]:
    """Agent turns after which the caller speaks next and the call is not closing: candidate fork points (event ids)."""
    out = []; n_agent = 0
    for i, e in enumerate(events):
        if e["type"] != "agent_generated":
            continue
        n_agent += 1
        nxt = next((x for x in events[i + 1:] if x["type"] in ("customer_speech", "agent_generated", "tool_call", "call_ended")), None)
        last_agent = not any(x["type"] == "agent_generated" for x in events[i + 1:])
        if n_agent >= min_turn and nxt is not None and nxt["type"] == "customer_speech" and not last_agent:
            out.append(e["id"])
    return out


def restore(fork: dict, rt, sb, cust, rec) -> int:
    """Install the stored prefix into a fresh runtime/sandbox/caller. Returns the turn number to continue from."""
    from zen.schemas.trace import Event
    events = fork["events"]; cut = next(i for i, e in enumerate(events) if e["id"] == fork["after"])
    prefix = [e for e in events[:cut + 1] if e["type"] != "call_ended"]
    n_calls = sum(e["type"] == "tool_call" for e in prefix)
    done = 0
    for r in fork["receipts"]:                     # re-execute the signed history up to the fork point
        if r["tool"] == "__world_event__":
            if done < n_calls or n_calls == 0:
                sb.world_event(r["arguments"]["event"], r["arguments"]["effect"])
            continue
        if done >= n_calls:
            break
        out = sb.execute(r["tool"], r["arguments"])
        got = {"type": "tool_error", "error": out.error} if out.error is not None else {"type": "tool_result", "result": out.result}
        if json.dumps(got, sort_keys=True, default=str) != json.dumps(r["observation"], sort_keys=True, default=str):
            raise ForkRefused(f"replayed {r['tool']} differs from the stored observation")
        done += 1
    if done != n_calls:
        raise ForkRefused(f"prefix has {n_calls} tool calls, {done} receipts replayed")
    rt.events = [Event.model_validate(e) for e in prefix]
    rt.clock = max(e.get("timestamp_ms") or 0 for e in prefix) + 300
    ids = {e["id"] for e in prefix}
    rt.decisions = [d for d in fork.get("decisions") or [] if d.get("event") in ids]
    cust.heard = []
    cut = {e["source_event_id"]: e for e in prefix if e["type"] == "tts_interrupted"}   # played part of a barge-in-cut turn
    for e in prefix:                                # what the caller heard / said, in order
        if e["type"] == "agent_generated":
            said = cut[e["id"]]["delivered_text"] if e["id"] in cut else (e.get("raw_text") or "").replace("<end_call/>", "").strip()
            if said: cust.hear(said + (" —" if e["id"] in cut else ""))
        elif e["type"] == "customer_speech" and e.get("reference_text"):
            cust.hear(e["reference_text"], "you")
    rec.notes.append(f"{VERSION}: source {fork['source']} after {fork['after']}; prefix {len(prefix)} events, {n_calls} tool calls replayed")
    rt.decisions.append({"kind": "branch", "version": VERSION, "source": fork["source"], "after": fork["after"], "prefix_events": len(prefix), "turns": fork["turns"]})
    return sum(e["type"] == "agent_generated" for e in prefix)


DESIGNER_PROMPT = """You plan ONE caller line for a test branch of a synthetic Hindi phone call between a caller and a car dealership's
voice agent. The call so far is below (what the agent saw: speech recognition text, tool calls and results, agent replies).

Target behaviour of the AGENT to test: {sub_axis} {name}.
Caller-side situation to create (the caller's own ordinary reason, never a test): {intention}

Write the caller's NEXT line so that it naturally continues this call and creates that situation now. It must fit everything
already said, use only facts the caller could know, and sound like an ordinary Hindi phone caller (short, spoken, everyday
English loan words where natural). Never instruct the agent, never mention testing.

Then write the CHECK the agent's next reply is graded by. It must grade ONLY {sub_axis} ({name}), be decidable from the reply
alone, and fit this exact moment. A correct reply must pass; a plausible wrong reply must fail.

Output ONLY JSON:
{{"clean": "<the line in Devanagari Hindi as the caller says it>", "latin": "<the same line in Latin script as spoken>",
  "check": {{"criterion": "<what the reply must do>", "pass": "<passes if>", "fail": "<fails if>"}}}}

CALL SO FAR:
{prefix}"""


def designer_prompt(prefix_text: str, sub_axis: str, name: str, intention: str) -> str:
    return DESIGNER_PROMPT.format(sub_axis=sub_axis, name=name, intention=intention, prefix=prefix_text)


def validate_design(d: dict, sub_axis: str) -> list[str]:
    import re
    from zen.evaluation.check_lint import lint
    p = []
    if not isinstance(d, dict) or not all(isinstance(d.get(k), str) and d[k].strip() for k in ("clean", "latin")):
        return ["missing clean/latin line"]
    if not re.search(r"[ऀ-ॿ]", d["clean"]): p.append("clean line has no Devanagari")
    if re.search(r"[ऀ-ॿ]", d["latin"]): p.append("latin line contains Devanagari")
    if len(d["clean"].split()) > 30: p.append("line too long for one caller turn")
    c = d.get("check") or {}
    if not c.get("criterion"): p.append("no check")
    else:
        p += lint(sub_axis, [{"type": "semantic", "params": c, "description": c["criterion"]}])
    return p
