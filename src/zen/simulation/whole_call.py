"""whole-call/2 (Method W for the 2026-11-24 A/B; experimental, not a default). One Sonnet request writes the full call from the situation card,
including the planned trigger lines. Code then plays it: every tool call is executed in the signed sandbox and its result REPLACES the author's, and
caller speech goes through the same deterministic channel as C+. Where reality differs from what the author assumed (tool result, error, or what the
agent received), the rest of the call is written again from that point (at most MAX_REGEN times)."""
from __future__ import annotations

import json
import re
from typing import Any

from zen.linguistics import guidance as G
from zen.providers.base import LLMRequest
from zen.schemas.checkpoint import Message
from zen.simulation import event_schedule as ES, realism_enforce as RE
from zen.simulation.channel_det import DeterministicRealiser
from zen.simulation.engine import END, RealisationFailed, SIM_VERSION, SimulationRecord, _check, _json, _sha, _trace, deployer_v2, flush
from zen.simulation.privacy import PrivacyGuardClient, allowed_from
from zen.simulation.runtime import Runtime
from zen.simulation.situation import build, customer_view

VERSION = "whole-call/2"
MAX_REGEN = 8

SYSTEM = """You write one complete, realistic phone call in Hindi between a customer and a business's voice agent: both sides and the agent's tool calls.

THE AGENT knows only its instructions, what it RECEIVED from the customer (a phone recogniser's Roman text, sometimes wrong or cut) and tool results. It follows its instructions exactly.
AGENT INSTRUCTIONS:
{agent}

THE CUSTOMER acts from their own private situation; the agent does not know it:
{customer}

BUSINESS RECORDS (for you, so tool results you write are right; the agent may state them only after a tool returned them):
{records}

TOOLS: {tools}

HOW PEOPLE SPEAK ON SUCH CALLS
- Agent: about 20 words in a typical turn, one point, at most one question; about half of the turns end in a question; never mention a tool, system, record or screen; numbers, times and
  dates as spoken words, never digits; Hindi in Devanagari, English words in Latin letters. Read back values before a change and get a clear yes.
- Customer: about 4 in 10 turns are 1-3 words; median about 5 words; questions are rare (1 turn in 20); answers only what was asked, ordinary spoken Hindi.
- Around {turns} customer turns in total. Natural opening ({direction}) and ending. The agent's closing turn ends with {end}.
{agent_guidance}

PLANNED CUSTOMER LINES. Each must appear once, word for word, as a customer turn at about the given customer turn number (after the named tool result, if one is named). Everything around
them must be natural, and the agent must answer them as its instructions require:
{triggers}
{events}

OUTPUT only JSON: {{"turns": [
 {{"speaker":"agent","text":"..."}},
 {{"speaker":"tool","name":"...","arguments":{{}},"result":{{}}}},
 {{"speaker":"customer","said":"<Devanagari, English words in Latin, no digits>","latin":"<the same words in a-z letters; numbers as digits>","mode":"reply"|"interrupt"|"silent","interrupt_after_words":<int, interrupt only>,"trigger":"<planned line id or empty>"}}]}}
An interrupt cuts the previous agent turn after that many words. silent = the caller says nothing for a few seconds."""

REDO = """The call so far, as it REALLY happened (tool results and received text are what the agent has):
{sofar}

{why}
Write the REST of the call from here, consistent with this. Planned lines still to come: {left}. Same JSON format, only the remaining turns."""


def _leaves(o: Any, p: str = "") -> dict[str, str]:
    if isinstance(o, dict): return {k2: v2 for k, v in o.items() for k2, v2 in _leaves(v, f"{p}.{k}").items()}
    if isinstance(o, list): return {k2: v2 for i, v in enumerate(o) for k2, v2 in _leaves(v, f"{p}[{i}]").items()}
    return {p: str(o)}


def contradicts(written: Any, outcome) -> str | None:
    """Why the real tool outcome does not fit what the author wrote; None when every real value was written as it is. Missing = contradicts."""
    if outcome.error is not None:
        return None if isinstance(written, dict) and "error" in written else "the tool failed: " + json.dumps(outcome.error, ensure_ascii=False)
    if not isinstance(written, dict) or "error" in written: return "the tool succeeded"
    a, b = _leaves(written), _leaves(outcome.result); gen = re.compile(r"receipt|request_id|_id$|\bid$|timestamp|created|reference|idempotent", re.I)
    diff = [k for k, v in b.items() if not gen.search(k) and a.get(k) != v]
    return f"the real result differs in {diff[:4]}" if diff else None


def prompt(sit, world, agent_guidance: str, triggers: list[dict], events: str, direction: str) -> str:
    tr = "\n".join(f'- id "{t["id"]}", customer turn {t["from_turn"] + 1} or soon after{", after " + t["after_tool"] + " returned" if t.get("after_tool") else ""}: "{t["clean"]}"' for t in triggers) or "(none)"
    return SYSTEM.format(agent=world.agent_system_prompt, customer=json.dumps(customer_view(sit), ensure_ascii=False), records=json.dumps(world.initial_state, ensure_ascii=False, default=str)[:9000],
                         tools=json.dumps(world.tool_schemas, ensure_ascii=False), turns=ES.turn_target(f"{sit.id}|{sit.seed}"), direction=direction, end=END, agent_guidance=agent_guidance,
                         triggers=tr, events=events)


async def run(sit, client) -> SimulationRecord:
    rec = SimulationRecord(SIM_VERSION, "W", sit.id, _sha(sit.model_dump_json()))
    try:
        return await _run(sit, client, rec)
    except Exception as e:  # noqa: BLE001
        raise RealisationFailed(rec, e) from e


async def _run(sit, client, rec):
    from zen.simulation.receipts import ReceiptSandbox
    world = build(sit); sb = ReceiptSandbox(world.sandbox(), f"SIT-{sit.id}-W")
    gcl = PrivacyGuardClient(client, allowed_from(world.initial_state) | set(sit.synthetic_identifiers), rec.privacy_log, rec.payloads)
    terms = list(world.language.automotive_terms_retained_in_english or [])
    ga = G.for_agent(sit.language, sit.domain, [], english_terms=terms, seed=sit.seed, whole_call=True)
    world.agent_system_prompt = deployer_v2(world.agent_system_prompt, ga.text)
    direction = sit.direction or world.scenario.direction
    trig = list((sit.generation_intent or {}).get("triggers") or []); by = {t["id"]: t for t in trig}
    rt = Runtime(sit.language, dict(sit.channel), sit.seed, DeterministicRealiser(f"{sit.id}|{sit.seed}"))
    sched = ES.Schedule(sit, list(world.scenario.tools)) if ES.on() else None
    ev = ""
    rt.start()
    if sched:
        sched.arm(rt, sb)
        ev = "\n".join(x for k, x in (("no_input", "Include one silent customer turn mid-call; the agent checks the line and the customer comes back."),
                                      ("agent_interrupted", "Once, mid-call, the customer interrupts a longer agent turn.")) if k in sched.planned)
    system = prompt(sit, world, ga.text, trig, ev, direction)
    done: list[dict] = []; fired: set[str] = set(); regen = []; nt = 0

    async def author(msg: str, k: int) -> list[dict]:
        r = await gcl.complete(LLMRequest(system=system, stage="whole_call_author", max_tokens=24000, stable_prefix=len(system), messages=[Message(role="user", content=msg)], metadata={"ref": f"{sit.id}-W-{k}"}))
        rec.requests.append({"role": "author", "step": k, "stage": "whole_call_author", "system_sha256": _sha(system)}); rec.responses.append({"role": "author", "step": k, "text": r.text, "model": r.model}); flush(rec)
        t = _json(r.text).get("turns")
        if not isinstance(t, list) or not t: raise ValueError("author returned no turns")
        return t

    queue = await author("Write the call.", 0); ended = "unknown"; closing = False

    async def redo(why: str):
        nonlocal queue
        if len(regen) >= MAX_REGEN: raise ValueError("too many regenerations: " + why)
        regen.append(why[:160])
        left = "; ".join(f'"{by[i]["clean"]}"' for i in by if i not in fired) or "none"
        queue = await author(REDO.format(sofar="\n".join(json.dumps(x, ensure_ascii=False) for x in done), why=why, left=left), len(regen))

    while queue:
        t = queue.pop(0); sp = t.get("speaker")
        if sp == "agent":
            raw = RE.speak(t.get("text") or "") if RE.normalizer_on() else (t.get("text") or "")
            closing = END in raw; text = raw.replace(END, "").strip()
            if not text: continue
            nxt = queue[0] if queue else {}
            react = {"mode": "interrupt", "utterance": nxt.get("said", ""), "interrupt_after_words": nxt.get("interrupt_after_words")} if nxt.get("speaker") == "customer" and nxt.get("mode") == "interrupt" else None
            h = rt.agent_speech(text, react); done.append({"speaker": "agent", "said": h["heard"] + (" —" if h.get("cut") else "")})
            if closing and not react: ended = "agent"
            if h.get("customer_event"):
                if sched: sched.witnessed["agent_interrupted"] = h["barge_in_event"]
                nxt["_event"] = h["customer_event"]
        elif sp == "tool":
            nt += 1; cid = f"tc{nt}"; args = t.get("arguments") or {}; rt.tool_call(t.get("name", ""), args, cid); o = sb.execute(t.get("name", ""), args); rt.tool_outcome(t.get("name", ""), cid, o)
            done.append({"speaker": "tool", "name": t.get("name"), "arguments": args, "result": o.result if o.error is None else {"error": o.error}})
            why = contradicts(t.get("result"), o)
            if why: await redo(f"The last tool call did not return what you wrote ({why}).")
        elif sp == "customer":
            said = "" if t.get("mode") == "silent" else (t.get("said") or ""); tid = t.get("trigger") or ""
            p = by.get(tid) if tid not in fired else None
            if p and said.strip() != p["clean"].strip(): said = p["clean"]          # planned lines are verbatim
            rt.realiser.say(p["latin"] if p else (t.get("latin") or "")); rt.forced = (p.get("degrade") or "none") if p else None
            n0 = len(rt.events)
            await rt.customer_speech(said, [], existing_event=t.get("_event"))
            if not said and sched: sched.witnessed["no_input"] = rt.events[-1].id
            new = [e for e in rt.events[n0:]]; got = [e.text for e in new if e.type == "stt_final"]; ce = t.get("_event") or next((e.id for e in new if e.type == "customer_speech"), None)
            done.append({"speaker": "customer", "said": said, "agent_received": got})
            if p:
                fired.add(tid); rt.decisions.append({"kind": "scripted_trigger", "version": VERSION, "id": tid, "sub_axis": p["sub_axis"], "degrade": p.get("degrade"), "event": ce, "received": [e.id for e in new if e.type == "stt_final"]})
            if said and queue and (not got or any(e.stt_errors for e in new if e.type == "stt_final")):
                await redo("The agent did not receive the last customer turn as said; it knows only agent_received.")
            if closing: break
    if ended == "unknown": ended = "customer"
    rt.end(); rec.ended_by = ended
    if sched:
        es = sched.finish(rt.events); rt.decisions.append({"kind": "event_schedule", **es})
    rec.runtime_decisions = rt.decisions
    rec.notes += [f"{VERSION}: one author, code-executed tools; regenerations {len(regen)}", "asymmetry: the author knows both sides; the agent here is not an independent model"]
    rec.director_log.append({"whole_call": {"regenerations": regen, "planned": list(by), "fired": sorted(fired)}})
    rec.trace = _trace(sit, world, rt, sb, "W", {"author": client}, rec, "").model_dump()
    _check(rec, world, sb)
    return rec
