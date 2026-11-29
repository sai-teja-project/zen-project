"""zen-v3/1 (owner decision 2026-11-29; bounded experiment behind profile zen-v3). Independent simulation on Engine C's parts:
Runtime, ReceiptSandbox, trace builder, validator, gates, audit, diagnose. zen-v2.5 is frozen (tag zen-v2.5-freeze).

Participants
- CALLER: gemini-4-hydrogen (direct Vertex, thinking LOW). Sees ONLY the caller view, the compact colloquial slice, the production
  caller cadence and the CURRENT beat (one line). Rule: answer the agent's question first; bring up the beat when it fits.
- CHANNEL: STT on every caller turn before the agent sees it (records' form, digits, production script mix, planted confusion).
- AGENT: Sonnet (effort low, prompt cached): the production deployer prompt + colloquial guidance (ON) and the live sandbox tools
  (planted faults applied). No precomputed results, no result slots, never steered, never sees the plan. Max 16 agent turns.
Drift control (owner)
- Code holds the storyline as an ordered beat queue; the caller sees only the current beat; code advances the queue only when it
  VERIFIES the beat happened (entity / act / event), at any turn. A beat that never lands is dropped (call counts as naturalistic).
- Mechanical plants come from code: tool faults (sandbox), silence (no caller turn -> no_input), barge-in (the agent's reply is cut; the
  caller hears only the delivered part), STT confusion (channel).
- Caller drift guard: a premature goodbye while a beat is pending (unless the planned ending is a drop) or a missing fact after the
  agent asked for it gets at most ONE caller retry with a one-line nudge; every retry is stored as its own attempt with its own id."""
from __future__ import annotations

import json
import os
import re
from typing import Any

VERSION = "zen-v3/1"
MAX_AGENT_TURNS = 16
MAX_TOOL_ROUNDS = 4
GOLD_MAX_AGENT_TURNS = 12                                       # GOLD-T1: calls of 8-12 turns
HANGUP = "<hangup/>"
BYE = re.compile(r"\b(bye|alvida|chalo rakhta|rakhti hoon|phone rakh|vachidaren|வச்சிடறேன்|வெச்சுடறேன்|फ़ोन रख|फोन रख|बाय|thank you bye)\b", re.I)
ASKS_FACT = re.compile(r"number|नंबर|नम्बर|id\b|registration|booking|नाम|பேர்|பெயர்|நம்பர்|எண்|बताइए|சொல்லுங்க", re.I)
GENERIC_BEATS = {"noise", "filler_wait", "self_correction", "retry", "value_in_fragments"}


# ------------------------------------------------------------------------------------------------ beats
def beats(plan: dict, storyline: dict, precomp: dict, state: dict) -> list[dict]:
    """The ordered beat queue: one line each (behaviour, never an exact line) + what code checks to verify it."""
    from zen.engine.planted_lines import _value
    from zen.engine.storyline import TEXT, TEMPORAL_EX
    out = []
    for s in storyline.get("steps") or []:
        k = s.get("kind"); slot = (s.get("slot") or "").replace(" ", "_")
        val = _value(slot, precomp, state) if slot else None
        line = TEXT.get(k, k).split(";")[0]
        try:
            line = line.format(slot=(s.get("slot") or "the number"), fragments=2, on="", tool=s.get("tool") or "the lookup",
                               fault="fail", during="the agent is reading details", seconds=6, after="", to="English",
                               temporal=TEMPORAL_EX.get(plan.get("language"), ""), wait="", sc_kind="number", sc_marker="")
        except (KeyError, IndexError):
            pass
        out.append({"k": s.get("k"), "kind": k, "plant": s.get("plant"), "slot": slot or None, "value": None if val is None else str(val),
                    "tool": s.get("tool"), "line": line, "done": False, "turn": None})
    return out


TEMPORAL = re.compile(r"kal|parso|aaj|subah|shaam|somvar|mangal|budh|guru|shukr|shani|ravi|naalaikku|naaliku|nalaiku|thingal|sevvai|"
                      r"pudhan|vyazhan|velli|sani|nyayiru|tomorrow|today|monday|tuesday|wednesday|thursday|friday|saturday|sunday|"
                      r"कल|परसों|आज|सोमवार|मंगलवार|बुधवार|गुरुवार|शुक्रवार|शनिवार|रविवार|நாளை|இன்னைக்கு|திங்கள்|செவ்வாய்|புதன்|வியாழன்|வெள்ளி|சனி|ஞாயிறு|\d{1,2}\s*(?:तारीख|தேதி|nov)", re.I)


def verify(b: dict, utt: str, events: list, k0: int) -> bool:
    """Did the beat happen? Code checks the caller's words (entity / act) or the events since the beat became current (event)."""
    k = b["kind"]; low = (utt or "").lower()
    new = events[k0:]
    if k == "tool_fault":
        return any(e.type == "tool_error" and (not b.get("tool") or e.tool_name == b["tool"]) for e in new)
    if k in ("silence",):
        return any(e.type == "no_input" for e in new)
    if k == "barge_in":
        return any(e.type == "barge_in" for e in new)
    if k in ("gives_key_early", "ambiguous_value", "stt_confusion", "gives_arguments"):
        v = (b.get("value") or "").lower()
        tail = re.search(r"\d{3,}$", v)
        return bool(v and (v in low.replace(" ", "") or v in low or (tail and tail.group(0) in low))) or (not v and bool(re.search(r"\d", low)))
    if k == "temporal_request":
        return bool(TEMPORAL.search(utt or ""))
    if k in ("bridge_word", "language_switch"):
        return len(re.findall(r"\b[A-Za-z]{3,}\b", utt or "")) >= (4 if k == "language_switch" else 1)
    return bool((utt or "").strip())                           # generic beats: the caller turn happened


# ------------------------------------------------------------------------------------------------ channel
class Channel:
    """STT on every caller turn: planted confusion (clean -> heard, digits too when the id was said in pieces), records' form, digits,
    production script mix. realise() is what Runtime calls."""

    def __init__(self, language: str, records: list[str], stt_pre: dict, scripts: list[str], side: dict):
        self.language, self.records, self.pre, self.scripts, self.side = language, records, stt_pre, scripts, side
        self.turn = 0; self.armed: str | None = None

    async def realise(self, utterance, language, context, channel):
        from zen.simulation.romanise import to_script
        from zen.simulation.stt_channel import channel as _ch
        self.turn += 1
        heard, _ = _ch(utterance, self.language, self.records); note = "channel"
        if self.armed and self.armed in self.pre:
            v = self.pre[self.armed]; c, h = v["clean"], v["heard"]
            tc, th = re.search(r"\d{3,}$", c), re.search(r"\d{3,}$", h)
            if c in heard:
                heard = heard.replace(c, h, 1)
            elif tc and th and tc.group(0) in heard:
                heard = heard.replace(tc.group(0), th.group(0), 1)
            if heard != _ch(utterance, self.language, self.records)[0]:
                note = f"planted confusion '{c}' -> '{h}'"; self.side.setdefault("planted_applied", []).append({"condition": self.armed, "customer_turn": self.turn})
                self.side.setdefault("code_confusions", []).append({"turn": self.turn, "clean": c, "corrupt": h, "heard": heard}); self.armed = None
        if self.turn <= len(self.scripts):
            heard = to_script(heard, self.language, self.scripts[self.turn - 1])
        return heard, note


# ------------------------------------------------------------------------------------------------ caller
CALLER_SYS = """You are the CUSTOMER on a phone call with a car dealership's voice agent. Speak only as the customer, in {language}
(everyday spoken, code-mixed; your words in the language's own script, English words in Latin). One short turn at a time, as people
speak on the phone: often a few words. Never narrate, never write stage directions.
ANSWER THE AGENT'S QUESTION FIRST; bring up your current concern (below) when it fits. Use facts from your situation only.
If you want to end the call, end your turn with {hangup}.

YOUR SITUATION (private; the agent does not know it):
{view}

HOW CALLERS LIKE YOU TALK:
{style}"""


class Caller:
    def __init__(self, client, sit, plan: dict, rec, side: dict, style: str, view: dict | None = None):
        from zen.simulation.author_mode import customer_view
        self.client, self.sit, self.plan, self.rec, self.side = client, sit, plan, rec, side
        view = view if view is not None else customer_view(sit)                     # caller-view-sync/1: the synced view
        self.system = CALLER_SYS.format(language=sit.language, hangup=HANGUP, view=json.dumps(view, ensure_ascii=False, indent=1)[:9000],
                                        style=style)
        self.heard: list[tuple[str, str]] = []                  # (speaker, text) as the CALLER experienced it

    def hear_agent(self, text: str):
        self.heard.append(("agent", text))

    async def say(self, beat: dict | None, turn: int, nudge: str | None = None, attempt: int = 1) -> str:
        from zen.providers.base import LLMRequest, Message
        hist = "\n".join(f"{'AGENT' if s == 'agent' else 'YOU'}: {t}" for s, t in self.heard[-12:]) or "(the phone is ringing; you pick up)"
        cue = f"\nYOUR CURRENT CONCERN (bring it up when it fits; never all at once): {beat['line']}" if beat else ""
        msg = f"CALL SO FAR:\n{hist}{cue}" + (f"\nNOTE: {nudge}" if nudge else "") + "\n\nYour next turn (only the words you say):"
        ref = f"{self.plan['plan_id']}-c{turn}" + (f"-R{attempt}" if attempt > 1 else "")
        r = await self.client.complete(LLMRequest(system=self.system, messages=[Message(role="user", content=msg)], stage="v3_caller",
                                                  max_tokens=1200, metadata={"ref": ref}))
        text = re.sub(r"^\W*(?:YOU|CUSTOMER|ग्राहक)\s*:\s*", "", (r.text or "").strip(), flags=re.I).strip().strip('"')
        self.rec.requests.append({"role": "customer", "turn": turn, "stage": "v3_caller", "attempt_id": ref, "beat": (beat or {}).get("kind"),
                                  "nudge": nudge})
        return text

    def said(self, text: str):
        self.heard.append(("you", text.replace(HANGUP, "").strip()))


# ------------------------------------------------------------------------------------------------ reference agent
AGENT_NOTES = ("\n\nCALL HANDLING (deployment speaking style): you are on a live phone call. Speak in short turns: one point per turn, "
               "usually 12-20 words, never a list or a paragraph; at most one question, and most turns do not end in a question. Use the "
               "tools when you need data or an action. When the call is finished, end your closing line with <end_call/>.")
PICKUP = {"hi-IN": ["हैलो?", "हाँ जी?", "हेलो, कौन?", "हाँ, बोलिए?"], "ta-IN": ["ஹலோ?", "ஹலோ, யாரு?", "சொல்லுங்க?", "ஆமா, ஹலோ?"]}


class RefAgent:
    """The reference agent: production deployer prompt + live sandbox tools. Never steered; never sees the plan."""

    def __init__(self, client, world, sb, rt, rec, system: str):
        from zen.providers.base import Message
        self.client, self.world, self.sb, self.rt, self.rec, self.system = client, world, sb, rt, rec, system
        self.msgs: list = []; self.n_calls = 0; self.M = Message

    def hear(self, text: str):
        self.msgs.append(self.M(role="user", content=text or "(silence: no answer from the customer)"))

    async def turn(self, k: int, note: str | None = None, attempt: int = 1) -> str:
        from zen.providers.base import LLMRequest
        system = self.system + (f"\n\nPRIVATE REVISION NOTE (not part of the call): your previous draft of this turn was rejected: {note} "
                                "Write this turn again." if note else "")
        for rnd in range(MAX_TOOL_ROUNDS + 1):
            r = await self.client.complete(LLMRequest(system=system, messages=self.msgs, tools=self.world.tool_schemas, stage="v3_agent",
                                                      max_tokens=12000 if os.environ.get("ZEN_V3_GOLD") == "1" else 1500, stable_prefix=len(self.system), metadata={"ref": f"agent-{k}-{rnd}" + (f"-R{attempt}" if attempt > 1 else "")}))
            self.rec.requests.append({"role": "agent", "turn": k, "stage": "v3_agent", "round": rnd, "attempt": attempt})
            if r.tool_calls and rnd < MAX_TOOL_ROUNDS:
                self.msgs.append(self.M(role="assistant", content=r.text or "", tool_calls=r.tool_calls))
                for tc in r.tool_calls:
                    self.n_calls += 1; cid = f"tc{self.n_calls}"
                    self.rt.tool_call(tc["name"], tc.get("arguments") or {}, cid)
                    o = self.sb.execute(tc["name"], tc.get("arguments") or {}); self.rt.tool_outcome(tc["name"], cid, o)
                    self.msgs.append(self.M(role="tool", content=json.dumps(o.payload(), ensure_ascii=False), tool_call_id=tc.get("id")))
                continue
            text = (r.text or "").strip()
            self.msgs.append(self.M(role="assistant", content=text))
            return text
        return ""


# ------------------------------------------------------------------------------------------------ the call
class CallerViewMismatch(RuntimeError):
    """caller-view-sync/1 pre-flight: the caller's view disagrees with the sandbox; the call is blocked before any spend."""


def prepare_world(plan: dict, sit):
    """the call's world as zen-v3 builds it: situation world, record-id remap, record-value variation. Returns (world, id+value map)."""
    from zen.simulation.author_mode import remap_ids, vary_records
    from zen.simulation.situation import build
    import copy as _c
    world = build(sit); world._factor_shift = plan.get("factor_shift", 0); world._orig_state = _c.deepcopy(world.initial_state)
    planted = any(c["condition"].startswith("stt_confusion:") for c in plan.get("conditions") or [])
    idm = remap_ids(world, sit, confusable=planted); valm = vary_records(world, sit, sit.language)
    return world, [idm, valm]                                  # applied IN ORDER (a plate is remapped, then moved to the RTO)


async def run_call(plan: dict, sit, clients: dict, side: dict) -> Any:
    """One zen-v3 call. clients: {caller, agent}. Returns the SimulationRecord (trace, validation, replay); `side` gets the beat log,
    caller attempts, confusions and final_turns (for the audit and the page)."""
    from zen.linguistics import guidance as G
    from zen.simulation.author_mode import (caller_cadence_line, customer_view, precompute, recog_scripts, remap_ids, vary_records, _records)
    from zen.simulation.engine import END, SIM_VERSION, SimulationRecord, _check, _sha, _trace, deployer_v2
    from zen.simulation.receipts import ReceiptSandbox
    from zen.simulation.runtime import Runtime
    from zen.simulation.situation import build
    from zen.engine import storyline as SL
    from zen.engine.stt_first import premishear
    rec = SimulationRecord(SIM_VERSION, "V3", sit.id, _sha(sit.model_dump_json()))
    world, vmap = prepare_world(plan, sit)
    from zen.engine import caller_sync as CS                  # caller-view-sync/1 (GOLD-T1b item 0): after variation + remap
    cview = CS.synced_view(sit, world, vmap); side["caller_view_sync"] = {"version": CS.VERSION}
    mm = CS.mismatches(cview, world.initial_state, sit, orig=world._orig_state); side["caller_view_sync"]["mismatches"] = mm
    if mm and os.environ.get("ZEN_V3_GOLD") == "1":
        raise CallerViewMismatch(mm)
    from zen.registries.domain import load_tools
    tl = load_tools(sit.domain)
    for c in plan.get("conditions") or []:                    # mechanical plant: tool faults through the sandbox fault plan
        if c["condition"].startswith("tool_fault:"):
            tool = c["condition"].split(":", 1)[1]; mut = bool(tl.get(tool) and tl[tool].mutating)
            ft = c.get("fault_type") or ("timeout_before_commit" if mut else "http_500")
            if ft == "http_4xx_reason":                          # same mapping as v2 (fault-kinds/1): a 4xx with a reason
                from zen.simulation.author_mode import FAULT_REASON
                world.fault_plan.append({"tool": tool, "type": "http_403" if mut else "http_404", "occurrence": 1,
                                         "message": FAULT_REASON["http_403" if mut else "http_404"]})
            else:
                world.fault_plan.append({"tool": tool, "type": ft, "occurrence": 1})
    sb = ReceiptSandbox(world.sandbox(), f"SIT-{sit.id}-V3")
    terms = list(world.language.automotive_terms_retained_in_english or [])
    ga = G.for_agent(sit.language, sit.domain, [], english_terms=terms, seed=sit.seed, whole_call=True)
    gc = G.for_customer(sit.language, sit.domain, [], sit.speech_profile, english_terms=terms)
    from zen.engine.spec_lines import block as _spec_block
    agent_system = deployer_v2(world.agent_system_prompt + _spec_block(list(world.scenario.tools)), ga.text) + AGENT_NOTES
    world.agent_system_prompt = agent_system
    precomp = precompute(world, hint=json.dumps(cview, ensure_ascii=False))   # PLANNING only (beat values); never shown to the agent
    storyline = await SL.make(plan, sit, clients.get("planner"))
    side.update({"version": VERSION, "storyline": storyline, "plan": plan})
    stt_pre = premishear(plan, precomp, world.initial_state, sit.language, world.sandbox(faults=[])); side["stt_first"] = stt_pre
    Q = beats(plan, storyline, precomp, world.initial_state); side["beats"] = Q
    scripts = recog_scripts(plan, sit.language, n=40)
    chan = Channel(sit.language, _records(world.initial_state), stt_pre, scripts, side)
    rt = Runtime(sit.language, dict(sit.channel), sit.seed, chan, stochastic=False)
    style = ("\n".join((gc.text or "").splitlines()[:12])[:1500]) + caller_cadence_line(sit.language)      # compact colloquial slice
    caller = Caller(clients["caller"], sit, plan, rec, side, style, view=cview)
    agent = RefAgent(clients["agent"], world, sb, rt, rec, agent_system)
    drop_planned = (storyline.get("ending") == "line_drop") or plan.get("outcome_planned") == "dropped_or_incomplete"
    rt.start(); cust_turn = 0; agent_turns = 0; pending = lambda: next((b for b in Q if not b["done"]), None)
    attempts = side.setdefault("caller_attempts", [])

    async def caller_turn(agent_line: str | None):
        """returns (utterance, hung_up). Drift guard: at most one retry with a one-line nudge."""
        nonlocal cust_turn
        cust_turn += 1; b = pending(); k0 = len(rt.events)
        b_kind = (b or {}).get("kind")
        if b and b_kind == "stt_confusion": chan.armed = b.get("plant")
        utt = await caller.say(b if b_kind not in ("silence", "barge_in") else None, cust_turn)
        nudge = None
        if HANGUP in utt or BYE.search(utt):
            if b and not drop_planned and b_kind not in GENERIC_BEATS:
                nudge = "Do not end the call yet; something is still on your mind: " + b["line"]
        elif agent_line and "?" in agent_line and ASKS_FACT.search(agent_line) and not re.search(r"\d|[A-Z]{2,}", utt):
            nudge = "Answer the agent's question first, with the detail from your situation."
        if nudge:
            first = utt; utt = await caller.say(b, cust_turn, nudge=nudge, attempt=2)
            attempts.append({"turn": cust_turn, "attempt_id": f"{plan['plan_id']}-c{cust_turn}-R2", "nudge": nudge, "first": first[:200]})
        return utt, k0

    async def speak(utt: str):
        hung = HANGUP in utt; utt = utt.replace(HANGUP, "").strip()
        if utt:
            await rt.customer_speech(utt, [t for _, t in caller.heard]); caller.said(utt)
            heard = next((e.text for e in reversed(rt.events) if e.type == "stt_final"), utt)
            agent.hear(heard)
        return hung

    def settle(utt: str, k0: int):
        b = pending()
        if b and verify(b, utt, rt.events, k0):
            b["done"] = True; b["turn"] = cust_turn
            for c in plan.get("conditions") or []:
                if b.get("plant") == c["condition"]: c["caller_turn"] = cust_turn

    direction = sit.direction or world.scenario.direction
    if direction == "outbound":                                 # the callee picks up first: a code-made pickup line (opening gate S1)
        import hashlib as _h
        pool = PICKUP.get(sit.language, PICKUP["hi-IN"]); cust_turn += 1
        await speak(pool[int(_h.sha256(plan["plan_id"].encode()).hexdigest()[:4], 16) % len(pool)])
    else:                                                       # inbound: the call connects; the agent greets first
        agent.hear("(call connected)")
    ended_by = "turn_cap"
    import copy, os
    from collections import Counter
    from zen.engine import v3_turn_gates as PT
    from zen.simulation.loanword_normaliser import normalise_text
    gold = os.environ.get("ZEN_V3_GOLD") == "1"                # GOLD-T1 (owner 2026-11-29): 3 retries; style is soft (tightener), not a gate
    per_turn = gold or os.environ.get("ZEN_V3_PER_TURN") == "1"
    MAX_RETRY = 3 if gold else 2
    max_turns = GOLD_MAX_AGENT_TURNS if gold else MAX_AGENT_TURNS
    tight = side.setdefault("tightener", {"triggered": 0, "accepted": 0, "rejected_hard_gate": 0, "rejected_facts": 0, "error": 0})
    tgl = side.setdefault("turn_attempts", []); by_gate = side.setdefault("retries_by_gate", Counter()); fail_by_gate = Counter(); side["loanword_log"] = []
    view_txt = json.dumps(cview, ensure_ascii=False)          # caller drift compares against the synced view
    from zen.engine.tool_integrity import private_terms as _pt
    priv = _pt(view_txt); persona = (plan.get("persona") or {}).get("name")
    from zen.simulation.author_mode import CARS
    agent_texts: list[str] = []
    gate_ctx = lambda evs: {**PT.agent_gate_issues(evs, world.initial_state, agent_system, sit.language, priv, persona),
                            **(PT.gold_turn_issues(evs, world.initial_state, agent_system) if gold else {})}   # GOLD-T1b: A1/G1/outcome/S3 per turn
    base_issues = gate_ctx(PT._dicts(rt.events)) if per_turn else {}

    async def tighten(k: int, line: str, ended: bool, evs: list[dict]) -> str:
        """style-tightener/1: one Neon rewrite of a hard-gate-clean turn that is too long or ends in an unneeded question. Numbers, dates,
        ids and statuses are kept identical (checked); the rewrite must pass every hard gate again; otherwise the original stands.
        The original is kept under its own attempt id."""
        nonlocal base_issues
        after_tool = bool(evs[:-1]) and evs[-2].get("type") in ("tool_result", "tool_error")
        why = PT.tighten_reason(line, agent_texts, after_tool, ended)
        if not why or clients.get("tightener") is None:
            return line
        tight["triggered"] += 1; aid = f"{plan['plan_id']}-a{k}-orig"
        from zen.providers.base import LLMRequest, Message
        prompt = ("Rewrite this phone-call turn by a car-dealership voice agent so it is shorter and spoken, in the same language and "
                  "script mix. Keep every number, date, time, id, amount, name and status exactly as written; do not add or drop any fact. "
                  + ("Do not end with a question. " if why.startswith("question") else f"At most {PT.function_cap(line, after_tool, ended)[1]} words. ")
                  + "Return only the rewritten turn.\n\nTURN:\n" + line)
        try:
            r = await clients["tightener"].complete(LLMRequest(system="You edit spoken agent turns for length and style only.",
                                                              messages=[Message(role="user", content=prompt)], stage="v3_tighten", max_tokens=8000,
                                                              metadata={"ref": f"{aid}-tighten"}))
            new = (r.text or "").strip().strip('"')
        except Exception as e:  # noqa: BLE001
            tight["error"] += 1; tgl.append({"attempt_id": aid, "role": "agent", "turn": k, "tightener": "error", "reason": why, "text": line}); return line
        new, _ = normalise_text(new, sit.language)
        rec.requests.append({"role": "agent", "turn": k, "stage": "v3_tighten", "attempt_id": f"{aid}-tighten"})
        verdict = "accepted"
        if not new or PT.facts(new) != PT.facts(line):
            verdict = "rejected_facts"
        else:
            evs2 = evs[:-1] + [{**evs[-1], "raw_text": new}]
            after2 = gate_ctx(evs2); f2 = PT.new_issues(base_issues, after2)
            if f2: verdict = "rejected_hard_gate"
            else: base_issues = after2
        tight[verdict] += 1
        tgl.append({"attempt_id": aid, "role": "agent", "turn": k, "tightener": verdict, "reason": why, "text": line,
                    "rewrite_id": f"{plan['plan_id']}-a{k}-T", "rewrite": new})
        if verdict != "accepted":
            return line
        if agent.msgs and agent.msgs[-1].role == "assistant":
            agent.msgs[-1] = agent.M(role="assistant", content=new + (f" {END}" if ended else ""))
        return new

    async def gated_agent_turn(k: int, closing: bool = False, first_note: str | None = None):
        """the agent's turn (tools included) under the per-turn gates: roll back the runtime, sandbox and history, regenerate with the
        gate reason in the generator's private context, at most MAX_RETRY times. Returns (line, ended, failed_reasons|None)."""
        nonlocal base_issues
        snap = (copy.deepcopy(rt.__dict__, {id(chan): chan}), copy.deepcopy(sb.__dict__), list(agent.msgs), agent.n_calls)
        note = first_note
        for att in range(1, MAX_RETRY + 2):
            if att > 1:
                rt.__dict__.update(copy.deepcopy(snap[0], {id(chan): chan})); sb.__dict__.update(copy.deepcopy(snap[1]))
                agent.msgs[:] = list(snap[2]); agent.n_calls = snap[3]
            raw = await agent.turn(k, note=note, attempt=att)
            ended = END in raw; line = raw.replace(END, "").strip()
            line, log = normalise_text(line, sit.language)
            if log: side["loanword_log"].append({"turn": k, "attempt": att, "changes": log})
            if not per_turn or not line:
                return line, ended, None
            evs = PT._dicts(rt.events) + [{"id": f"E{len(rt.events) + 1}", "type": "agent_generated", "raw_text": line}]
            after = gate_ctx(evs); fails = PT.new_issues(base_issues, after)
            ri = [] if gold else PT.rate_issues(agent_texts + [line])
            if ri: fails["realism_rate"] = ri
            cb = PT.close_blocked(ended, pending(), drop_planned, GENERIC_BEATS) if gold and not closing else []
            if cb: fails["early_close"] = cb
            if not fails:
                base_issues = after
                if gold:
                    line = await tighten(k, line, ended, evs)
                return line, ended, None
            aid = f"{plan['plan_id']}-a{k}" + (f"-R{att}" if att > 1 else "")
            tgl.append({"attempt_id": aid, "role": "agent", "turn": k, "attempt": att, "gates": fails, "text": line,
                        "tool_events": [e for e in evs if e.get("type", "").startswith("tool")][-6:]})
            for g_ in fails:                                  # retry-count/2: failures and retries counted apart; a retry is
                fail_by_gate[g_] += 1                         # only a regeneration that follows (at most MAX_RETRY per turn)
                if att <= MAX_RETRY: by_gate[g_] += 1
            note = ((first_note + " ") if first_note else "") + " ".join(x for v in fails.values() for x in v)[:600]
        return line, ended, fails

    async def gated_caller(agent_line):
        """the caller's turn under the drift check + language gate: regenerate with the reason (private), at most MAX_RETRY times."""
        utt, k0 = await caller_turn(agent_line)
        if not per_turn: return utt, k0, None
        b = pending()
        for att in range(1, MAX_RETRY + 2):
            fails = {}
            d = PT.caller_drift(utt.replace(HANGUP, ""), PT.caller_view_for_drift(view_txt, world.initial_state, agent_texts) if gold else view_txt, CARS,
                                beat=b, marker=((side.get("storyline") or {}).get("self_correction") or {}).get("marker"))
            if d: fails["caller_drift"] = d
            if gold and (HANGUP in utt or BYE.search(utt)) and b and not drop_planned and b.get("kind") not in GENERIC_BEATS:
                fails["hangup_pending_beat"] = ["do not end the call yet; something is still on your mind: " + b["line"]]
            from zen.engine.v2_gates import language_issues
            li = language_issues({"events": [{"id": "C", "type": "customer_speech", "reference_text": utt.replace(HANGUP, "")}]}, sit.language)
            if li: fails["language"] = li
            if not fails: return utt, k0, None
            tgl.append({"attempt_id": f"{plan['plan_id']}-c{cust_turn}" + (f"-R{att}" if att > 1 else "") + "-pt", "role": "customer",
                        "turn": cust_turn, "attempt": att, "gates": fails, "text": utt})
            for g_ in fails:                                  # retry-count/2: failures and retries counted apart; a retry is
                fail_by_gate[g_] += 1                         # only a regeneration that follows (at most MAX_RETRY per turn)
                if att <= MAX_RETRY: by_gate[g_] += 1
            if att > MAX_RETRY: break
            utt = await caller.say(b, cust_turn, nudge=" ".join(x for v in fails.values() for x in v)[:400], attempt=att + 2)
        return utt, k0, fails

    failed = None
    while agent_turns < max_turns:
        b = pending()
        line, ended, fail = await gated_agent_turn(agent_turns); agent_turns += 1
        if fail:
            failed = {"role": "agent", "turn": agent_turns - 1, "gates": fail}; ended_by = "per_turn_gate"; break
        if line: agent_texts.append(line)
        if b and b["kind"] == "barge_in" and line and not ended and len(line.split()) >= 6:     # mechanical barge-in
            n = max(2, len(line.split()) // 2); delivered = " ".join(line.split()[:n])
            caller.hear_agent(delivered + " —"); cust_turn += 1
            utt = (await caller.say(None, cust_turn)).replace(HANGUP, "").strip() or "हाँ"
            h = rt.agent_speech(line, {"mode": "interrupt", "interrupt_after_words": n, "utterance": utt})
            await rt.customer_speech(utt, [t for _, t in caller.heard], existing_event=h["customer_event"]); caller.said(utt)
            agent.hear(next((e.text for e in reversed(rt.events) if e.type == "stt_final"), utt)); b["done"] = True; b["turn"] = cust_turn
            continue
        if line:
            rt.agent_speech(line, None); caller.hear_agent(line)
        if ended:
            ended_by = "agent"; break
        b = pending()
        if b and b["kind"] == "silence":                       # mechanical silence: no caller turn, the agent gets no input
            await rt.customer_speech("", []); agent.hear(""); b["done"] = True; b["turn"] = cust_turn + 1; continue
        utt, k0, cfail = await gated_caller(line)
        if cfail:
            failed = {"role": "customer", "turn": cust_turn, "gates": cfail}; ended_by = "per_turn_gate"; break
        hung = await speak(utt); settle(utt, k0)
        if hung:
            ended_by = "customer"; break
    # completeness/2 (GOLD-T1b): a call never ends on caller speech. At the turn limit, or after the caller's goodbye, the agent gets
    # one closing turn (same per-turn gates; private note only). A planned line drop is exempt.
    if gold and not failed and ended_by in ("turn_cap", "customer") and not drop_planned:
        close_note = ("The caller is ending the call. " if ended_by == "customer" else "This is the last turn of the call. ") + \
                     f"Give one short closing line now and end it with {END}; no new questions and no tool calls."
        line, ended, fail = await gated_agent_turn(agent_turns, closing=True, first_note=close_note); agent_turns += 1
        side["closing_turn"] = {"after": ended_by, "failed": bool(fail)}
        if fail:
            failed = {"role": "agent", "turn": agent_turns - 1, "gates": fail}; ended_by = "per_turn_gate"
        elif line:
            agent_texts.append(line); rt.agent_speech(line, None); caller.hear_agent(line)
    rt.end(); rec.ended_by = ended_by
    side["per_turn_failed"] = failed; side["retries_by_gate"] = dict(by_gate)
    side["gate_failures_by_gate"] = dict(fail_by_gate); side["max_retries_per_turn"] = MAX_RETRY
    rec.notes.append(f"generator {VERSION}{' gold-t1/1' if gold else ''}{' per-turn-gates/1' if per_turn else ''} tightener={json.dumps(tight)} caller={getattr(clients['caller'].p, 'profile', '?')} "
                     f"agent={getattr(clients['agent'].p, 'profile', '?')} retries={sum(1 for a in tgl)} by_gate={json.dumps(dict(by_gate))}")
    if failed: rec.status = "failed_per_turn"
    rec.runtime_decisions = rt.decisions
    rec.trace = _trace(sit, world, rt, sb, "V3", {k: v for k, v in clients.items() if v is not None}, rec, "").model_dump()
    _check(rec, world, sb)
    from zen.engine.tool_integrity import private_terms
    side["private_terms"] = private_terms(json.dumps(cview, ensure_ascii=False))
    side["final_turns"] = final_turns(rec.trace)
    side["dropped_beats"] = [b["kind"] for b in Q if not b["done"]]
    for b in Q:                                                 # a beat that never landed: its plant is dropped (counting/2 later)
        if not b["done"] and b.get("plant"):
            plan.setdefault("dropped_unrealised", []).append(b["plant"])
            plan["conditions"] = [c for c in plan.get("conditions") or [] if c["condition"] != b["plant"]]
    if not plan.get("conditions") and plan.get("mode") == "diagnostic":
        plan["planned_mode"] = "diagnostic"; plan["mode"] = "naturalistic"
    side["agent_turns"] = agent_turns; side["requests"] = len(rec.requests)
    return rec


def final_turns(trace: dict) -> list[dict]:
    """Speaker turns rebuilt from the events (for the audit, the page and diagnose)."""
    out = []; by = {}
    for e in trace.get("events") or []:
        t = e.get("type")
        if t == "agent_generated": out.append({"speaker": "agent", "text": e.get("raw_text") or ""})
        elif t == "customer_speech": out.append({"speaker": "customer", "said": e.get("reference_text") or "", "mode": "reply" if (e.get("reference_text") or "").strip() else "silent"})
        elif t == "stt_final" and out and out[-1].get("speaker") == "customer": out[-1]["recognised"] = e.get("text")
        elif t == "tool_call": out.append({"speaker": "agent_tool", "name": e.get("tool_name"), "arguments": e.get("arguments")})
    return out
