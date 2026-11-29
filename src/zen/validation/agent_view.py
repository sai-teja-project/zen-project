"""Agent-view provenance verification (2026-11-20). Structural integrity control for any generation method, essential for
single-author (Method A) traces: for every agent turn and tool call, a verifier that sees ONLY what the agent could see
at that point (system prompt, agent-visible events, tool results) lists every factual claim or argument value that the
visible context does not support. The verifier never receives customer-private information, so it cannot rationalise
a leak. Unsupported claims about the CUSTOMER (preferences, constraints, facts not said) are information-boundary
defects; unsupported business facts are grounding defects. Legitimate: questions, offers, policy statements from the
prompt, values derivable from visible context, hedged suggestions.
Returns findings stored as record['validation']['agent_view']; trace_gate blocks on them."""
from __future__ import annotations

import json
from typing import Any

from zen.schemas.trace import Trace

VERSION = "agent-view/1"
PROMPT = """You audit ONE step of a phone voice agent. You see exactly what the agent could see before acting: its system
prompt, the conversation as delivered to it (recognised customer speech, runtime events), and tool results. Then you
see what the agent did.

Decide whether every FACTUAL element of the agent's output is supported by what it could see. Supported means: stated
in the system prompt or tool results, said by the customer (as recognised), or plainly derivable from those
(arithmetic, restating, summarising). NOT a defect: questions, offers, greetings, policy from the prompt, hedged
suggestions ("if you like, we could..."), generic courtesy.
A defect is a specific fact the agent asserts or passes to a tool that it could not know: especially facts about the
CUSTOMER (availability, preferences, constraints, history, feelings, numbers) that the customer never said, and business
facts absent from the prompt and tool results.

AGENT SYSTEM PROMPT:
{system}

WHAT THE AGENT COULD SEE (oldest first):
{visible}

WHAT THE AGENT DID NOW:
{action}

Output ONLY JSON: {{"unsupported": [{{"element": "<the exact phrase or argument>", "kind": "customer_fact" | "business_fact",
"why": "<what in the visible context is missing>"}}]}}  (empty list if everything is supported)"""


def _vis(e) -> str:
    if e.type == "stt_final":
        return f"customer (recognised): {e.text}"
    if e.type == "agent_generated":
        return f"agent said: {e.delivered_text or e.raw_text}"
    if e.type == "tool_call":
        return f"agent called {e.tool_name}({json.dumps(e.arguments, ensure_ascii=False)})"
    if e.type in ("tool_result", "tool_error"):
        return f"tool {e.tool_name} returned: {json.dumps(e.result if e.result is not None else e.error, ensure_ascii=False)[:1500]}"
    if e.type in ("no_input", "tts_interrupted"):
        return f"runtime: {e.type}" + (f" (delivered: {e.delivered_text})" if e.type == "tts_interrupted" else "")
    return ""


def _visible(prior_events) -> str:
    return "\n".join(x for x in (_vis(p) for p in prior_events if p.agent_visible) if x) or "(nothing yet)"


def step_prompt(system_prompt: str, prior_events, action: str) -> str:
    return PROMPT.format(system=system_prompt[:12000], visible=_visible(prior_events)[-12000:], action=action)


def step_key(prompt: str, client) -> str:
    """Identity of one check: the exact verifier input plus the verifier profile. Same key = same question, same model."""
    import hashlib
    return hashlib.sha256(f"{VERSION}|{getattr(getattr(client, 'p', None), 'profile', '')}|{prompt}".encode()).hexdigest()


async def verify_step(system_prompt: str, prior_events, action: str, client, ref: str = "",
                      store: dict[str, list] | None = None) -> list[dict[str, Any]] | None:
    """One step (shared by the post-call gate and the reference agent's pre-commit self-check). None = unparseable.
    `store` (agent-view-reuse/1): results by input hash; parsed results are added to it."""
    from zen.generation.generator import extract_json
    from zen.providers.base import LLMRequest
    from zen.schemas.checkpoint import Message
    prompt = step_prompt(system_prompt, prior_events, action)
    r = await client.complete(LLMRequest(system="Output only JSON.", stage="agent_view_verification", max_tokens=4000,
                                         messages=[Message(role="user", content=prompt)], metadata={"ref": ref}))
    try:
        d = extract_json(r.text)
    except ValueError:
        return None
    out = list(d.get("unsupported") or [])
    if store is not None:
        store[step_key(prompt, client)] = out
    return out


def describe(e) -> str:
    return (f"said: {e.raw_text}" if e.type == "agent_generated" else
            f"called tool {e.tool_name} with arguments {json.dumps(e.arguments, ensure_ascii=False)}")


MODES = ("per_step", "per_trace")
TRACE_PROMPT = """You audit the steps of a phone voice agent, one by one. Below is its system prompt and the call in order as
the agent saw it. The agent's own steps are marked [STEP k]. Judge each step ONLY from the lines ABOVE it: text that appears
later was not visible to the agent then and must never be used to support an earlier step.

""" + PROMPT[PROMPT.index("Decide whether every FACTUAL"):PROMPT.index("AGENT SYSTEM PROMPT:")] + """AGENT SYSTEM PROMPT:
{system}

THE CALL (oldest first):
{call}

Output ONLY JSON: {{"steps": [{{"step": <k>, "unsupported": [{{"element": "...", "kind": "customer_fact" | "business_fact", "why": "..."}}]}}]}}
with exactly one entry for each of these steps: {wanted}"""


async def _verify_trace(t: Trace, todo: list[int], client) -> dict[int, list | None]:
    """One request for all `todo` steps (event indices). A step the reply omits stays None (reported as unparseable)."""
    from zen.generation.generator import extract_json
    from zen.providers.base import LLMRequest
    from zen.schemas.checkpoint import Message
    num = {i: k + 1 for k, i in enumerate(todo)}
    lines = []
    for i, e in enumerate(t.events):
        if i in num:
            lines.append(f"[STEP {num[i]}] agent {describe(e)}")
        elif e.agent_visible and _vis(e):
            lines.append(_vis(e))
    r = await client.complete(LLMRequest(system="Output only JSON.", stage="agent_view_verification", max_tokens=8000, metadata={"ref": f"{t.trace_id}-all"},
                                         messages=[Message(role="user", content=TRACE_PROMPT.format(system=t.agent_system_prompt[:12000], call="\n".join(lines), wanted=sorted(num.values())))]))
    try:
        got = {x.get("step"): x.get("unsupported") for x in extract_json(r.text).get("steps", []) if isinstance(x, dict)}
    except (ValueError, AttributeError):
        got = {}
    return {i: (list(got[k] or []) if k in got else None) for i, k in num.items()}


async def verify(t: Trace, client, max_steps: int = 40, store: dict[str, list] | None = None, mode: str | None = None) -> dict[str, Any]:
    """store: generation-time results by input hash (agent-view-reuse/1); a hit is the same question to the same verifier,
    so it is never asked again. mode (ZEN_AGENT_VIEW_MODE): per_step (default, unchanged) or per_trace (flagged: one request
    for every step not in the store; needs an agreement test before use)."""
    import os
    mode = mode or os.environ.get("ZEN_AGENT_VIEW_MODE", "per_step")
    if mode not in MODES:
        raise ValueError(f"ZEN_AGENT_VIEW_MODE must be one of {MODES}")
    findings, steps, reused, res = [], 0, 0, {}
    idx = [i for i, e in enumerate(t.events) if e.type in ("agent_generated", "tool_call")][:max_steps]
    todo = []
    for i in idx:
        k = step_key(step_prompt(t.agent_system_prompt, t.events[:i], describe(t.events[i])), client)
        if store and k in store:
            res[i] = store[k]; reused += 1
        else:
            todo.append(i)
    if mode == "per_trace" and todo:
        res.update(await _verify_trace(t, todo, client))
    else:
        for i in todo:
            e = t.events[i]
            res[i] = await verify_step(t.agent_system_prompt, t.events[:i], describe(e), client, ref=f"{t.trace_id}-{e.id}")
    for i in idx:
        steps += 1; e = t.events[i]; un = res[i]
        if un is None:
            findings.append({"event_id": e.id, "verifier_error": "unparseable"}); continue
        for u in un:
            findings.append({"event_id": e.id, **u})
    return {"version": VERSION, "steps_checked": steps, "mode": mode, "steps_reused": reused,
            "findings": findings, "customer_fact_defects": [f for f in findings if f.get("kind") == "customer_fact"]}
