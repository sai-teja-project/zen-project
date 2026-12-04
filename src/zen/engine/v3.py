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

from zen.engine.caller_guard import hangup_is_premature, must_answer_first
from zen.engine import turn_budget as TB
from zen.live import events as LV
from zen.simulation.opening import is_gold

VERSION = "zen-v3/1"
MAX_AGENT_TURNS = 16
MAX_TOOL_ROUNDS = 4
GOLD_MAX_AGENT_TURNS = 12                                       # GOLD-T1: calls of 8-12 turns
HANGUP = "<hangup/>"
BYE = re.compile(r"\b(bye|alvida|chalo rakhta|rakhti hoon|phone rakh|vachidaren|வச்சிடறேன்|வெச்சுடறேன்|फ़ोन रख|फोन रख|बाय|thank you bye)\b", re.I)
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


# caller-routing/1 (owner 2026-12-03, item 3): the caller is shown only what the CALLER does. Beats that describe the agent or the system (the agent fills a wait, retries,
# its tool fails, its recogniser mishears) stay in the beat queue for verification but are never shown to the caller; the caller version of stt_confusion is "give the value".
AGENT_SIDE_BEATS = {"filler_wait", "retry", "tool_fault"}
AGENT_SIDE_STYLE = re.compile(r"\b(?:the|a good|a) (?:phone )?agent\b|\bphone agent\b", re.I)
CALLER_WORDS = re.compile(r"\b(?:caller|callers|customer|people|you)\b", re.I)


def caller_line(b: dict | None) -> str | None:
    """the text of a beat as the caller may see it, or None when the beat is not a caller concern."""
    if not b or b.get("kind") in AGENT_SIDE_BEATS: return None
    if b.get("kind") == "stt_confusion": return f"when the agent asks for it, you give the {(b.get('slot') or 'number').replace('_', ' ')}"
    return b.get("line")


def caller_style_lines(text: str, n: int = 12, cap: int = 1500) -> str:
    """the compact colloquial slice for the caller: lines whose subject is the agent (a skill about how an AGENT speaks) are dropped, then the first n lines."""
    keep = [l for l in (text or "").splitlines() if not (AGENT_SIDE_STYLE.search(l) and not CALLER_WORDS.search(l))]
    return "\n".join(keep[:n])[:cap]


TEMPORAL = re.compile(r"kal|parso|aaj|subah|shaam|somvar|mangal|budh|guru|shukr|shani|ravi|naalaikku|naaliku|nalaiku|thingal|sevvai|"
                      r"pudhan|vyazhan|velli|sani|nyayiru|tomorrow|today|monday|tuesday|wednesday|thursday|friday|saturday|sunday|"
                      r"कल|परसों|आज|सोमवार|मंगलवार|बुधवार|गुरुवार|शुक्रवार|शनिवार|रविवार|நாளை|இன்னைக்கு|திங்கள்|செவ்வாய்|புதன்|வியாழன்|வெள்ளி|சனி|ஞாயிறு|\d{1,2}\s*(?:तारीख|தேதி|nov)", re.I)


EVENT_BEATS = {"tool_fault", "silence", "barge_in"}
BEAT_VERIFY_VERSION = "beat-verify/3"


def _spoken_number(utt: str, distinct: int = 1) -> bool:
    """the utterance says >= `distinct` different numbers in words or digits (an ambiguous value needs two: 'three lakh or three and a half lakh')."""
    from zen.validation.spoken_numbers import heard_values
    try: return len({v for v, _ in heard_values(utt or "") if v >= 10}) >= distinct
    except Exception: return False


def verify(b: dict, utt: str, events: list, k0: int, applied: bool = False) -> bool:
    """Did the beat happen? Code checks the caller's words (entity / act) or the events since the beat became current (event).
    beat-verify/3 (amendment 26): an stt_confusion beat is realised ONLY when the channel applied the corruption to the recognised text
    (`applied`, from side.planted_applied for this condition and customer turn). The caller's words never verify it: in the Tamil baseline and
    wave 1 the beat had no value, so any digit in the caller's line marked it done while the corruption was never applied."""
    k = b["kind"]; low = (utt or "").lower()
    if k == "stt_confusion": return bool(applied)
    # beat-verify/2 (owner 2026-11-30): an EVENT plant (tool fault, silence, barge-in) is checked over the whole call. The sandbox
    # fires a planted fault on the tool's first call whatever beat is current, and that happens in the AGENT turn before the
    # caller turn's window (k0), so the old window never saw it (GOLD-T1b 000, 004, 008: fault fired, recorded as dropped).
    new = events if k in EVENT_BEATS else events[k0:]
    if k == "tool_fault":
        from zen.engine import correctness1 as C1
        if C1.active():                                       # beat-verify/4 (correctness-1/4): empty_result / partial_result / schema_mismatch faults are annotated tool_results, not tool_errors
            return any((e.type == "tool_error" or (e.type == "tool_result" and (getattr(e, "annotations", None) or {}).get("fault"))) and (not b.get("tool") or e.tool_name == b["tool"]) for e in new)
        return any(e.type == "tool_error" and (not b.get("tool") or e.tool_name == b["tool"]) for e in new)
    if k in ("silence",):
        return any(e.type == "no_input" for e in new)
    if k == "barge_in":
        return any(e.type == "barge_in" for e in new)
    if k in ("gives_key_early", "ambiguous_value", "gives_arguments"):
        v = (b.get("value") or "").lower()
        tail = re.search(r"\d{3,}$", v)
        from zen.engine import correctness1 as C1
        spoken = bool(C1.active() and not v and _spoken_number(utt, 2 if k == "ambiguous_value" else 1))               # beat-verify/4 (c1): a caller says amounts in words ("तीन लाख"), not digits
        return bool(v and (v in low.replace(" ", "") or v in low or (tail and tail.group(0) in low))) or (not v and bool(re.search(r"\d", low))) or spoken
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
        heard, rules = _ch(utterance, self.language, self.records); note = "channel"; after_channel = heard; planted_rule = None
        if self.armed and self.armed in self.pre:
            v = self.pre[self.armed]; c, h = v["clean"], v["heard"]
            tc, th = re.search(r"\d{3,}$", c), re.search(r"\d{3,}$", h)
            if c in heard:
                heard = heard.replace(c, h, 1)
            elif tc and th and tc.group(0) in heard:
                heard = heard.replace(tc.group(0), th.group(0), 1)
            if heard != _ch(utterance, self.language, self.records)[0]:
                planted_rule = {"condition": self.armed, "clean": c, "heard": h}
                note = f"planted confusion '{c}' -> '{h}'"; self.side.setdefault("planted_applied", []).append({"condition": self.armed, "customer_turn": self.turn})
                self.side.setdefault("code_confusions", []).append({"turn": self.turn, "clean": c, "corrupt": h, "heard": heard}); self.armed = None
        from zen.simulation.stt_channel import noise_gap                # stt-noise-gap/1 (amendment 13c)
        heard, gaps = noise_gap(heard)
        if gaps: note = (note + "; " if note else "") + f"noise gap ({gaps} span(s) dropped)"
        before_script = heard; script = None
        if self.scripts:                                                # stt-profile/1: one deployment profile, deterministic rule
            from zen.simulation import stt_profile as SP
            script = self.scripts[0]; heard = SP.apply(heard, self.language, script, self.side.setdefault("stt_profile_state", {"profile": script}))
        LV.emit("decision", "stt", {"what": "stt_corruption", "clean": utterance, "after_channel_rules": after_channel, "channel_rules": rules,
                                    "planted": planted_rule, "armed": self.armed, "before_script": before_script, "script": script, "heard": heard,
                                    "note": note}, turn_=self.turn)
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
        from zen.engine import correctness1 as C1                  # correctness-1 (profile zen-v3-gold-c1 only): one length source, move-conditioned
        self.c1 = C1.active()
        if self.c1: view = C1.strip_view(view)
        self.system = (C1.CALLER_SYS_C1 if self.c1 else CALLER_SYS).format(language=sit.language, hangup=HANGUP, view=json.dumps(view, ensure_ascii=False, indent=1)[:9000],
                                        style=style)
        from zen.simulation import caller_realism as CR            # amendment 10 (PROPOSED; off unless ZEN_CALLER_REALISM=1)
        if CR.enabled(): self.system += (C1.STYLE_C1 if self.c1 else CR.STYLE)
        self.heard: list[tuple[str, str]] = []                  # (speaker, text) as the CALLER experienced it

    def hear_agent(self, text: str):
        self.heard.append(("agent", text))

    async def say(self, beat: dict | None, turn: int, nudge: str | None = None, attempt: int = 1) -> str:
        from zen.providers.base import LLMRequest, Message
        hist = "\n".join(f"{'AGENT' if s == 'agent' else 'YOU'}: {t}" for s, t in self.heard[-12:]) or "(the phone is ringing; you pick up)"
        cue = f"\nYOUR CURRENT CONCERN (bring it up when it fits; never all at once): {caller_line(beat)}" if caller_line(beat) else ""
        from zen.simulation import caller_realism as CR
        if self.c1:                                                # correctness-1: ONE source, the production band of the move the agent's last turn calls for
            from zen.engine import correctness1 as C1
            last_agent = next((t_ for sp_, t_ in reversed(self.heard) if sp_ == "agent"), None)
            tg = C1.length_target(self.plan["plan_id"], turn, self.sit.language, last_agent)
            self.side.setdefault("caller_length_plan", []).append({"turn": turn, "attempt": attempt, "band": tg["move"], "move": tg["move"], "target": tg["target"], "median": tg["median"], "p90": tg["p90"]})
            LV.emit("decision", "engine", {"what": "caller_length_band", "band": tg["move"], "target": tg["target"], "median": tg["median"], "p90": tg["p90"], "attempt": attempt, "has_beat": bool(caller_line(beat))}, turn_=turn)
            nudge = ((nudge + " ") if nudge else "") + C1.length_note(tg, self.sit.language)
        elif CR.enabled():                                         # amendment 10: planned length band for this caller turn
            band = CR.length_band(self.plan["plan_id"], turn, self.sit.language, bool(caller_line(beat)))
            self.side.setdefault("caller_length_plan", []).append({"turn": turn, "attempt": attempt, "band": band[0]})
            LV.emit("decision", "engine", {"what": "caller_length_band", "band": band[0], "lo": band[1], "hi": band[2], "attempt": attempt, "has_beat": bool(caller_line(beat))}, turn_=turn)   # monitor telemetry only
            nudge = ((nudge + " ") if nudge else "") + CR.length_note(*band, self.sit.language)
        msg = f"CALL SO FAR:\n{hist}{cue}" + (f"\nNOTE: {nudge}" if nudge else "") + "\n\nYour next turn (only the words you say):"
        ref = f"{self.plan['plan_id']}-c{turn}" + (f"-R{attempt}" if attempt > 1 else "")
        r = await self.client.complete(LLMRequest(system=self.system, messages=[Message(role="user", content=msg)], stage="v3_caller",
                                                  max_tokens=1200, metadata={"ref": ref}))
        text = re.sub(r"^\W*(?:YOU|CUSTOMER|ग्राहक)\s*:\s*", "", (r.text or "").strip(), flags=re.I).strip().strip('"')
        from zen.engine.v3_turn_gates import strip_wrapper_tags      # caller-parse/2 (amendment 11): <answer>x</answer> -> x
        if self.c1:                                                # correctness-1: record the turn that raises a private intention; the marker never reaches the speech
            from zen.engine import correctness1 as C1
            for iid in C1.RAISED.findall(text): self.side.setdefault("intention_turns", []).append({"turn": turn, "attempt": attempt, "id": iid}); LV.emit("decision", "engine", {"what": "intention_raised", "id": iid, "attempt": attempt}, turn_=turn)
            text = C1.RAISED.sub("", text)
        text = strip_wrapper_tags(text)
        if CR.enabled() and self.side.get("caller_length_plan"):    # adherence: the caller's own words (before STT) for this attempt
            self.side["caller_length_plan"][-1]["words"] = len(text.replace(HANGUP, "").split())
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
        self.msgs: list = []; self.n_calls = 0; self.M = Message; self.plan_id = LV.call_id.get() or "call"   # call-id-refs/1

    def hear(self, text: str):
        self.msgs.append(self.M(role="user", content=text or "(silence: no answer from the customer)"))

    async def turn(self, k: int, note: str | None = None, attempt: int = 1) -> str:
        from zen.providers.base import LLMRequest
        system = self.system + (f"\n\nPRIVATE REVISION NOTE (not part of the call): your previous draft of this turn was rejected: {note} "
                                "Write this turn again." if note else "")
        for rnd in range(MAX_TOOL_ROUNDS + 1):
            r = await self.client.complete(LLMRequest(system=system, messages=self.msgs, tools=self.world.tool_schemas, stage="v3_agent",
                                                      max_tokens=12000 if is_gold() else 1500, stable_prefix=len(self.system), metadata={"ref": f"{self.plan_id}-agent-{k}-{rnd}" + (f"-R{attempt}" if attempt > 1 else ""), "call_id": self.plan_id}))
            self.rec.requests.append({"role": "agent", "turn": k, "stage": "v3_agent", "round": rnd, "attempt": attempt})
            if r.tool_calls and rnd < MAX_TOOL_ROUNDS:
                self.msgs.append(self.M(role="assistant", content=r.text or "", tool_calls=r.tool_calls))
                for tc in r.tool_calls:
                    self.n_calls += 1; cid = f"tc{self.n_calls}"
                    self.rt.tool_call(tc["name"], tc.get("arguments") or {}, cid)
                    LV.emit("tool_call", "agent", {"id": cid, "name": tc["name"], "arguments": tc.get("arguments") or {}})
                    o = self.sb.execute(tc["name"], tc.get("arguments") or {}); self.rt.tool_outcome(tc["name"], cid, o)
                    LV.emit("tool_error" if o.error is not None else "tool_result", "sandbox", {"id": cid, "name": tc["name"], "result": o.result, "error": o.error, "fault": o.fault, "committed": o.committed})
                    if o.state_delta: LV.emit("sandbox_diff", "sandbox", {"id": cid, "name": tc["name"], "delta": o.state_delta})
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
    LV.emit("decision", "engine", {"what": "world_build", "situation_id": sit.id, "seed": getattr(sit, "seed", None),
                                   "factor_shift": world._factor_shift, "initial_state": world._orig_state})
    idm = remap_ids(world, sit, confusable=planted); LV.emit("decision", "engine", {"what": "id_remap", "confusable": planted, "map": idm})
    valm = vary_records(world, sit, sit.language); LV.emit("decision", "engine", {"what": "record_variation", "map": valm, "state_after": world.initial_state})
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
    LV.call_id.set(plan["plan_id"]); LV.turn.set(None)
    LV.emit("plan", "planner", plan); LV.emit("situation", "planner", {"seed": getattr(sit, "seed", None), "situation": json.loads(sit.model_dump_json())})
    world, vmap = prepare_world(plan, sit)
    from zen.engine import caller_sync as CS                  # caller-view-sync/1 (GOLD-T1b item 0): after variation + remap
    cview = CS.synced_view(sit, world, vmap); side["caller_view_sync"] = {"version": CS.VERSION}
    mm = CS.mismatches(cview, world.initial_state, sit, orig=world._orig_state)
    from zen.engine import figure_check as FC                      # correctness-1 step 1: derived figures (refund = paid - deduction ...) are checked too; a record-figure violation blocks like any mismatch
    mm = mm + FC.blocking(cview, world.initial_state, sit); side["caller_view_sync"]["mismatches"] = mm
    LV.emit("decision", "engine", {"what": "caller_view_build", "version": CS.VERSION, "view": cview})
    LV.emit("decision", "engine", {"what": "caller_view_sync_check", "mismatches": mm, "verdict": "blocked" if mm and is_gold() else "pass" if not mm else "mismatch (not blocking)"})
    if mm and is_gold():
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
            LV.emit("decision", "engine", {"what": "plant_injection", "kind": "tool_fault", "condition": c["condition"], "fault": world.fault_plan[-1]})
    sb = ReceiptSandbox(world.sandbox(), f"SIT-{sit.id}-V3")
    terms = list(world.language.automotive_terms_retained_in_english or [])
    ga = G.for_agent(sit.language, sit.domain, [], english_terms=terms, seed=sit.seed, whole_call=True)
    gc = G.for_customer(sit.language, sit.domain, [], sit.speech_profile, english_terms=terms)
    from zen.engine.spec_lines import block as _spec_block
    agent_system = deployer_v2(world.agent_system_prompt + _spec_block(list(world.scenario.tools)), ga.text) + AGENT_NOTES
    from zen.engine import agent_prompt_b2 as B2
    _base_sys = agent_system
    if B2.active(): agent_system = B2.apply(agent_system, sit.language)       # amendment 27: profile zen-v3-gold-b2 only
    from zen.engine import correctness1 as C1                                 # correctness-1 step 3 (profile zen-v3-gold-c1 only)
    if C1.prompts_active(): agent_system = C1.apply_agent(agent_system, sit.language)
    from zen.simulation.engine import COACHING_MARKER as _CM, VOICE_STYLE as _VS
    _style = _VS.replace("REFERENCE-AGENT SPEAKING STYLE", "SPEAKING STYLE"); _spec = _spec_block(list(world.scenario.tools))
    _blocks = [("sop_business_prompt", len(world.agent_system_prompt), "registries/domains (deployer business prompt incl. SOP confirmations, persona, records)"),
               ("tool_spec_lines", len(_spec), "engine/spec_lines.py block"),
               ("voice_style_coaching", len(_CM) + len(_style) + 2, "simulation/engine.py VOICE_STYLE + COACHING_MARKER"),
               ("colloquial_skill_guidance", len(ga.text), "linguistics/guidance.py for_agent (skills + register examples)"),
               ("agent_notes", len(AGENT_NOTES), "engine/v3.py AGENT_NOTES")]
    if B2.active():
        from zen.simulation.engine import AGENT_RULES_2, AGENT_RULES_TEXT
        _blocks += [("b2_removed_voice_style_clauses", -sum(len(c) for c in B2.CLAUSES if c in _base_sys), "engine/agent_prompt_b2.py CLAUSES"), ("agent_rules_1", len(AGENT_RULES_TEXT), "simulation/engine.py AGENT_RULES_TEXT"),
                    ("agent_rules_2", len(AGENT_RULES_2), "simulation/engine.py AGENT_RULES_2"),
                    ("ref2_aggregate_line", len(B2.hi_line()) if (sit.language or "").startswith("hi") else 0, "engine/agent_prompt_b2.py hi_line (REF-2 hi/automotive ranges)")]
    LV.emit("decision", "engine", {"what": "prompt_blocks", "profile": (__import__("zen.simulation.opening", fromlist=["profile"]).profile() or {}).get("name"), "total_chars": len(agent_system),
                                   "blocks": [{"name": n, "chars": c, "est_tokens": round(c * 0.3), "source": src_} for n, c, src_ in _blocks], "note": "token figures are chars*0.3 estimates; exact input tokens are in the request ledger"})
    world.agent_system_prompt = agent_system
    LV.emit("sandbox_init", "sandbox", world.initial_state)
    precomp = precompute(world, hint=json.dumps(cview, ensure_ascii=False))   # PLANNING only (beat values); never shown to the agent
    storyline = await SL.make(plan, sit, clients.get("planner"))
    LV.emit("decision", "planner", {"what": "storyline_sampling", "seed": SL._seed(plan), "source": storyline.get("source"), "storyline": storyline})
    side.update({"version": VERSION, "storyline": storyline, "plan": plan})
    stt_pre = premishear(plan, precomp, world.initial_state, sit.language, world.sandbox(faults=[])); side["stt_first"] = stt_pre
    Q = beats(plan, storyline, precomp, world.initial_state); side["beats"] = Q
    LV.emit("storyline", "planner", {"storyline": storyline, "beats": Q, "stt_planted": stt_pre})
    scripts = recog_scripts(plan, sit.language, n=40)
    chan = Channel(sit.language, _records(world.initial_state), stt_pre, scripts, side)
    rt = Runtime(sit.language, dict(sit.channel), sit.seed, chan, stochastic=False)
    style = (C1.style_lines(gc.text) + C1.cadence_line_no_lengths(sit.language)) if C1.prompts_active() else caller_style_lines(gc.text) + caller_cadence_line(sit.language)      # compact colloquial slice
    caller = Caller(clients["caller"], sit, plan, rec, side, style, view=cview)
    agent = RefAgent(clients["agent"], world, sb, rt, rec, agent_system)
    drop_planned = (storyline.get("ending") == "line_drop") or plan.get("outcome_planned") == "dropped_or_incomplete"
    rt.start(); cust_turn = 0; agent_turns = 0; pending = lambda: next((b for b in Q if not b["done"]), None)
    attempts = side.setdefault("caller_attempts", [])

    def goal_done() -> bool:
        """the call's goal action or a hand-off has succeeded so far (call-ending/1 reading of the live events)."""
        from zen.engine import call_ending as CE
        g = CE.goal_status(plan.get("archetype") or "", list(rt.events))
        return bool(g["goal_done"] or g["handoff"])

    async def caller_turn(agent_line: str | None):
        """returns (utterance, hung_up). Drift guard: at most one retry with a one-line nudge."""
        nonlocal cust_turn
        cust_turn += 1; b = pending(); k0 = len(rt.events)
        b_kind = (b or {}).get("kind")
        if b and b_kind == "stt_confusion":
            chan.armed = b.get("plant"); LV.emit("decision", "engine", {"what": "plant_injection", "kind": "stt_confusion_armed", "condition": chan.armed}, turn_=cust_turn)
        utt = await caller.say(b if b_kind not in ("silence", "barge_in") else None, cust_turn)
        nudge = None
        if HANGUP in utt or BYE.search(utt):
            gd = goal_done()
            if hangup_is_premature(b_kind, gd, drop_planned, GENERIC_BEATS):
                nudge = "Do not end the call yet" + ((": something is still on your mind: " + caller_line(b)) if caller_line(b) else ".")
            elif b and b_kind not in GENERIC_BEATS and not drop_planned:
                side.setdefault("natural_hangups", []).append({"turn": cust_turn, "beat": b_kind, "goal_done": gd})      # not nudged: the goal is done
        elif must_answer_first(agent_line, utt):                # caller-drift-guard/2
            nudge = "Answer the agent's question first, with the detail from your situation."
        LV.emit("decision", "engine", {"what": "caller_drift_guard", "beat": b_kind, "retry": bool(nudge), "nudge": nudge}, turn_=cust_turn)
        if nudge:
            first = utt; LV.emit("retry", "gate", {"who": "caller", "attempt_id": f"{plan['plan_id']}-c{cust_turn}-R2", "attempt": 2, "reason": nudge, "first": first}, turn_=cust_turn)
            utt = await caller.say(b, cust_turn, nudge=nudge, attempt=2)
            attempts.append({"turn": cust_turn, "attempt_id": f"{plan['plan_id']}-c{cust_turn}-R2", "nudge": nudge, "first": first[:200], "regenerated": utt[:200],
                             "goal_done": goal_done(), "beat": b_kind, "beat_index": next((i for i, x in enumerate(Q) if x is b), None), "beats_pending": sum(1 for x in Q if not x["done"])})
        return utt, k0

    def mark_close():                                           # amendment 14b: the closing agent turn keeps its end_call marker
        e = next((x for x in reversed(rt.events) if x.type == "agent_generated"), None)
        if e is not None: e.annotations["end_call"] = True

    def emit_caller(utt: str, heard: str, barge: dict | None = None):
        """owner fix 7 (2026-12-01): EVERY caller turn reaches the live stream, a barge-in included (GOLD-T5 002 showed none)."""
        LV.emit("caller_said", "caller", {"text": utt, **({"barge_in": barge} if barge else {})}, turn_=cust_turn)
        LV.emit("stt_heard", "stt", {"text": heard, "planted": any(c.get("turn") == chan.turn for c in side.get("code_confusions") or []),
                                     "differs": heard != utt}, turn_=cust_turn)

    async def speak(utt: str):
        hung = HANGUP in utt; utt = utt.replace(HANGUP, "").strip()
        if utt:
            await rt.customer_speech(utt, [t for _, t in caller.heard]); caller.said(utt)
            heard = next((e.text for e in reversed(rt.events) if e.type == "stt_final"), utt)
            emit_caller(utt, heard)
            agent.hear(heard)
        return hung

    def settle(utt: str, k0: int):
        b = pending()
        applied = bool(b and b.get("plant") and any(x.get("condition") == b["plant"] and x.get("customer_turn") == chan.turn for x in side.get("planted_applied") or []))
        ok = bool(b and verify(b, utt, rt.events, k0, applied=applied))
        if b: LV.emit("decision", "engine", {"what": "beat_check", "beat": b, "utterance": utt, "events_since": len(rt.events) - k0, "advanced": ok}, turn_=cust_turn)
        if ok:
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
    gold = is_gold()                # GOLD-T1 (owner 2026-11-29): 3 retries; style is soft (tightener), not a gate
    per_turn = gold or os.environ.get("ZEN_V3_PER_TURN") == "1"
    MAX_RETRY = 3 if gold else 2
    max_turns = TB.agent_turn_cap(sit.language) if gold else MAX_AGENT_TURNS       # turn-budget/1: from the production distribution (owner 2026-12-01)
    free = [0]; extra = [0]
    side["turn_budget"] = {"version": TB.VERSION, "cap": max_turns, "p90_turns": TB.ref_p90_turns(sit.language), "grace_turns": TB.GRACE_TURNS, "legacy_cap": GOLD_MAX_AGENT_TURNS}
    tight = side.setdefault("tightener", {"triggered": 0, "accepted": 0, "rejected_hard_gate": 0, "rejected_facts": 0, "error": 0})
    tgl = side.setdefault("turn_attempts", []); by_gate = side.setdefault("retries_by_gate", Counter()); fail_by_gate = Counter(); side["loanword_log"] = []
    view_txt = json.dumps(cview, ensure_ascii=False)          # caller drift compares against the synced view
    from zen.engine.tool_integrity import private_terms as _pt
    priv = _pt(view_txt); persona = (plan.get("persona") or {}).get("name")
    from zen.simulation.author_mode import CARS
    agent_texts: list[str] = []
    from zen.engine import consent_gate as CG                      # amendment 28: per-turn gate unwarranted_consent_or_offer (profile zen-v3-gold-cg only)
    cg_on = gold and CG.active()
    c1_on = gold and C1.active()                                    # correctness-1/2: closing-question gate, close note, caller statement-repeat (profile zen-v3-gold-c1 only)
    side["closing_question_gate"] = {"active": c1_on, "fired": 0, "accepted_after_retries": 0, "close_allowed_after_decline": 0}
    cg_tools = CG.guarded_tool_names(sit.domain or "automotive", list(world.scenario.tools)) if cg_on else set()
    side["consent_gate"] = {"version": CG.VERSION, "active": cg_on, "guarded_tools": sorted(cg_tools), "fired": 0, "accepted_after_retries": 0}
    gate_ctx = lambda evs: {**PT.agent_gate_issues(evs, world.initial_state, agent_system, sit.language, priv, persona),
                            **(PT.gold_turn_issues(evs, world.initial_state, agent_system, c1=C1.active()) if gold else {}),   # GOLD-T1b: A1/G1/outcome/S3 per turn
                            **({CG.GATE: CG.consent_issues(evs, sit.language, cg_tools, agent_system)} if cg_on and CG.consent_issues(evs, sit.language, cg_tools, agent_system) else {})}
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
            tight["error"] += 1; LV.emit_exception("tightener", e, attempt_id=aid)
            LV.emit("tighten", "tightener", {"attempt_id": aid, "reason": why, "verdict": "error", "original": line, "rewrite": None}, turn_=k); tgl.append({"attempt_id": aid, "role": "agent", "turn": k, "tightener": "error", "reason": why, "text": line}); return line
        new0 = new; new, _lw = normalise_text(new, sit.language)
        LV.emit("decision", "engine", {"what": "loanword_normaliser", "on": "tightener rewrite", "changes": _lw, "before": new0, "after": new}, turn_=k)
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
        LV.emit("tighten", "tightener", {"attempt_id": aid, "rewrite_id": f"{plan['plan_id']}-a{k}-T", "reason": why, "verdict": verdict, "original": line, "rewrite": new}, turn_=k)
        tgl.append({"attempt_id": aid, "role": "agent", "turn": k, "tightener": verdict, "reason": why, "text": line,
                    "rewrite_id": f"{plan['plan_id']}-a{k}-T", "rewrite": new})
        if verdict != "accepted":
            return line
        if agent.msgs and agent.msgs[-1].role == "assistant":
            agent.msgs[-1] = agent.M(role="assistant", content=new + (f" {END}" if ended else ""))
        return new

    from zen.engine import adjudicator as AJ                       # amendment 12: the adjudicator client (None = gates reject on their own)
    adj_client = clients.get("adjudicator") if os.environ.get("ZEN_ADJUDICATE") == "1" else None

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
            LV.turn.set(k)
            if att > 1: LV.emit("retry", "gate", {"who": "agent", "attempt": att, "note": note})
            raw = await agent.turn(k, note=note, attempt=att)
            ended = END in raw; line = raw.replace(END, "").strip()
            line, log = normalise_text(line, sit.language)
            if log: side["loanword_log"].append({"turn": k, "attempt": att, "changes": log})
            LV.emit("decision", "engine", {"what": "loanword_normaliser", "attempt": att, "changes": log, "before": raw.replace(END, "").strip(), "after": line})
            if not per_turn or not line:
                if line: LV.emit("agent_said", "agent", {"text": line, "ended": ended, "attempt": att})
                return line, ended, None
            evs = PT._dicts(rt.events) + [{"id": f"E{len(rt.events) + 1}", "type": "agent_generated", "raw_text": line}]
            after = gate_ctx(evs); fails = PT.new_issues(base_issues, after)
            ri = [] if gold else PT.rate_issues(agent_texts + [line])
            if ri: fails["realism_rate"] = ri
            if cg_on and CG.GATE in fails: side["consent_gate"]["fired"] += 1
            if c1_on and not closing:
                cq = C1.closing_question_issues(agent_texts, line, goal_done())
                if cq: fails["closing_question"] = cq; side["closing_question_gate"]["fired"] += 1
                if att > MAX_RETRY and set(fails) == {"closing_question"}:        # this gate alone never rejects the call: the turn stands and is counted
                    fails.pop("closing_question"); side["closing_question_gate"]["accepted_after_retries"] += 1
                    LV.emit("decision", "gate", {"what": "closing_question_accepted_after_retries", "turn": k, "attempt": att})
            if cg_on and att > MAX_RETRY and set(fails) == {CG.GATE}:      # last attempt: this gate alone never rejects the call; the turn stands and is counted
                fails.pop(CG.GATE); side["consent_gate"]["accepted_after_retries"] += 1
                LV.emit("decision", "gate", {"what": "consent_gate_accepted_after_retries", "turn": k, "attempt": att})
            ho = PT.handoff_done(evs)
            cb = PT.close_blocked(ended, pending(), drop_planned, GENERIC_BEATS, handoff=ho) if gold and not closing else []
            if cb and c1_on:                                                 # correctness-1/2: the note never tells the agent to ask "anything else?" a second time
                asked_ = any(C1.anything_else_question(t_) for t_ in agent_texts)
                cb = C1.close_blocked_note(asked_, goal_done()) or []
                if asked_ and not cb: side["closing_question_gate"]["close_allowed_after_decline"] += 1
            if cb: fails["early_close"] = cb
            elif gold and ended and ho and pending():          # early-ending/2: closing after a successful transfer; pending beats are dropped
                side.setdefault("closed_after_handoff", []).append({"turn": k, "pending": (pending() or {}).get("kind")})
            LV.emit("gate_eval", "gate", {"who": "agent", "attempt": att, "inputs": {"candidate": line, "ended": ended, "closing": closing,
                    "trace_events_upto": len(rt.events), "base_issues": base_issues, "pending_beat": pending()},
                    "issues_after": after, "new_failures": fails, "verdict": "fail" if fails else "pass"})
            sem = {g_: v for g_, v in fails.items() if g_ in AJ.SEMANTIC_GATES} if adj_client is not None else {}
            if sem:                                            # adjudicate/1 (amendment 12): semantic gates flag; 3 Opus votes decide
                pa = max((i for i, e in enumerate(evs[:-1]) if e.get("type") == "agent_generated"), default=-1)
                ttools = [e for e in evs[pa + 1:-1] if (e.get("type") or "").startswith("tool")]
                for g_, v in sem.items():
                    msg = "; ".join(v)
                    evid = AJ.turn_evidence(evs[:-1], ttools, line, g_, msg, world.agent_system_prompt or "")
                    res = await AJ.adjudicate(adj_client, evid, f"{plan['plan_id']}-a{k}-att{att}-{g_}")
                    rec_ = {"stage": "per-turn", "attempt_id": f"{plan['plan_id']}-a{k}" + (f"-R{att}" if att > 1 else ""), "turn": k,
                            "attempt": att, "gate": g_, "message": msg, "text": line, "evidence": evid, **res}
                    side.setdefault("adjudications", []).append(rec_); LV.emit("adjudication", "adjudicator", rec_)
                    if res["decision"] == "clear":
                        fails.pop(g_)
                    else:
                        why = next((x["reason"] for x in res["votes"] if x["verdict"] == "REAL_ERROR"), "")
                        fails[g_] = [x + (f" (reviewer: {why})" if why else "") for x in v]
                LV.emit("gate_eval", "adjudicator", {"who": "agent", "attempt": att, "after_adjudication": fails, "verdict": "fail" if fails else "pass"})
            if not fails:
                base_issues = after
                LV.emit("gate_pass", "gate", {"who": "agent", "attempt": att, "text": line})
                if gold:
                    line = await tighten(k, line, ended, evs)
                LV.emit("agent_said", "agent", {"text": line, "ended": ended, "attempt": att})
                return line, ended, None
            aid = f"{plan['plan_id']}-a{k}" + (f"-R{att}" if att > 1 else "")
            LV.emit("gate_fail", "gate", {"who": "agent", "attempt_id": aid, "attempt": att, "gates": fails, "text": line})
            tgl.append({"attempt_id": aid, "role": "agent", "turn": k, "attempt": att, "gates": fails, "text": line,
                        "tool_events": [e for e in evs if e.get("type", "").startswith("tool")][-6:]})
            for g_ in fails:                                  # retry-count/2: failures and retries counted apart; a retry is
                fail_by_gate[g_] += 1                         # only a regeneration that follows (at most MAX_RETRY per turn)
                if att <= MAX_RETRY: by_gate[g_] += 1
            note = ((first_note + " ") if first_note else "") + " ".join(x for v in fails.values() for x in v)[:600]
            LV.emit("decision", "gate", {"what": "retry_decision", "who": "agent", "attempt": att, "retry": att <= MAX_RETRY, "max_retry": MAX_RETRY,
                                         "next_attempt_id": f"{plan['plan_id']}-a{k}-R{att + 1}" if att <= MAX_RETRY else None, "private_note": note})
        return line, ended, fails

    _gm = re.search(r"AGENT PERSONA: you are \w+ \((male|female)\)", world.agent_system_prompt or "")
    agent_gender = _gm.group(1) if _gm else None                   # caller-checks/1: the agent persona's gender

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
            if gold and (HANGUP in utt or BYE.search(utt)) and hangup_is_premature(b.get("kind") if b else None, goal_done(), drop_planned, GENERIC_BEATS):
                fails["hangup_pending_beat"] = ["do not end the call yet" + ((": something is still on your mind: " + caller_line(b)) if caller_line(b) else "")]
            from zen.engine.v2_gates import language_issues
            li = language_issues({"events": [{"id": "C", "type": "customer_speech", "reference_text": utt.replace(HANGUP, "")}]}, sit.language)
            if li: fails["language"] = li
            if gold and not li and not any(b_.get("kind") == "language_switch" for b_ in Q):      # language-en/1 (correctness-1, owner 2026-12-03): a hi/ta caller does not speak whole English sentences
                from zen.evaluation.confirmation import language_of_turn
                L_ = language_of_turn(utt.replace(HANGUP, ""), sit.language)
                if L_["full_english"] and L_["latin_words"] >= 6 and L_["english_stop_share"] >= 0.3:
                    fails["language_en"] = [f"speak {sit.language}: write your words in its own script; English words may be mixed in, whole English sentences may not"]
            if att > MAX_RETRY and set(fails) == {"language_en"}:                                  # this gate alone never rejects the call: the turn stands and is counted
                fails.pop("language_en"); side["caller_english_accepted"] = side.get("caller_english_accepted", 0) + 1
            if gold:                                               # caller-checks/1 (amendment 11)
                mk = PT.markup_tags(utt)
                if mk: fails["markup"] = [f"write only the words you say; remove {mk[:3]}"]
                ad = PT.caller_address_issues(utt.replace(HANGUP, ""), agent_gender)
                if ad: fails["address"] = ad
                rp = PT.caller_repeat_issues(utt.replace(HANGUP, ""), list(caller.heard))
                if rp: fails["repeat_answered"] = rp
            LV.emit("gate_eval", "gate", {"who": "caller", "attempt": att, "inputs": {"candidate": utt, "beat": b, "drift_view_mode": "gold" if gold else "view"},
                    "failures": fails, "verdict": "fail" if fails else "pass"}, turn_=cust_turn)
            if not fails:
                LV.emit("gate_pass", "gate", {"who": "caller", "attempt": att, "text": utt}, turn_=cust_turn); return utt, k0, None
            LV.emit("gate_fail", "gate", {"who": "caller", "attempt_id": f"{plan['plan_id']}-c{cust_turn}" + (f"-R{att}" if att > 1 else "") + "-pt", "attempt": att, "gates": fails, "text": utt}, turn_=cust_turn)
            if att <= MAX_RETRY: LV.emit("retry", "gate", {"who": "caller", "attempt": att + 1}, turn_=cust_turn)
            tgl.append({"attempt_id": f"{plan['plan_id']}-c{cust_turn}" + (f"-R{att}" if att > 1 else "") + "-pt", "role": "customer",
                        "turn": cust_turn, "attempt": att, "gates": fails, "text": utt})
            for g_ in fails:                                  # retry-count/2: failures and retries counted apart; a retry is
                fail_by_gate[g_] += 1                         # only a regeneration that follows (at most MAX_RETRY per turn)
                if att <= MAX_RETRY: by_gate[g_] += 1
            LV.emit("decision", "gate", {"what": "retry_decision", "who": "caller", "attempt": att, "retry": att <= MAX_RETRY, "max_retry": MAX_RETRY}, turn_=cust_turn)
            if att > MAX_RETRY: break
            utt = await caller.say(b, cust_turn, nudge=" ".join(x for v in fails.values() for x in v)[:400], attempt=att + 2)
        return utt, k0, fails

    failed = None
    while True:
        go, grace = TB.may_continue(agent_turns, free[0], max_turns, gold and not goal_done(), drop_planned, extra[0])
        if not go: break
        if grace: extra[0] += 1; side["turn_budget"]["grace_used"] = extra[0]; LV.emit("decision", "engine", {"what": "turn_budget_grace", "agent_turns": agent_turns, "cap": max_turns, "free_beat_turns": free[0], "grace": extra[0]})
        b = pending()
        if b and b["kind"] in ("filler_wait", "barge_in"): free[0] += 1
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
            heard_ = next((e.text for e in reversed(rt.events) if e.type == "stt_final"), utt)
            emit_caller(utt, heard_, {"interrupted_agent_turn": agent_turns - 1, "after_words": n})
            agent.hear(heard_); b["done"] = True; b["turn"] = cust_turn
            continue
        if line:
            rt.agent_speech(line, None); caller.hear_agent(line)
        if ended:
            if line: mark_close()
            ended_by = "agent"; break
        b = pending()
        if b and b["kind"] == "silence":                       # mechanical silence: no caller turn, the agent gets no input
            await rt.customer_speech("", []); agent.hear(""); b["done"] = True; b["turn"] = cust_turn + 1; free[0] += 2; continue     # the silence and the agent turn that answers it
        utt, k0, cfail = await gated_caller(line)
        if cfail:
            failed = {"role": "customer", "turn": cust_turn, "gates": cfail}; ended_by = "per_turn_gate"; break
        hung = await speak(utt); settle(utt, k0)
        if hung:
            rt._add("customer_state_update", ["evaluator"], annotations={"hung_up": True, "source": "caller"})   # amendment 14a: a real hang-up
            ended_by = "customer"; break
    # completeness/2 (GOLD-T1b): a call never ends on caller speech. At the turn limit, or after the caller's goodbye, the agent gets
    # one closing turn (same per-turn gates; private note only). A planned line drop is exempt.
    # amendment 14a: a planned drop skips the closing only when the caller really hung up; a planned drop that ran to the cap still
    # gets the closing turn (GOLD-T4 007, 011 ended on a caller line at the cap because the plan alone exempted them).
    if gold and not failed and ended_by in ("turn_cap", "customer") and not (drop_planned and ended_by == "customer"):
        close_note = TB.closing_note(ended_by, not goal_done()).replace("{END}", END)
        if c1_on: close_note += C1.closing_repeat_note(agent_texts[-1] if agent_texts else "")            # correctness-1/4: the closing turn after the caller's goodbye must not repeat the agent's own sign-off
        line, ended, fail = await gated_agent_turn(agent_turns, closing=True, first_note=close_note); agent_turns += 1
        side["closing_turn"] = {"after": ended_by, "failed": bool(fail), "goal_pending": not goal_done()}
        side["turn_budget"].update({"free_beat_turns": free[0], "agent_turns_at_close": agent_turns})
        if fail:
            failed = {"role": "agent", "turn": agent_turns - 1, "gates": fail}; ended_by = "per_turn_gate"
        elif line:
            agent_texts.append(line); rt.agent_speech(line, None); caller.hear_agent(line)
            if ended: mark_close()
    rt.end(); rec.ended_by = ended_by
    side["per_turn_failed"] = failed; side["retries_by_gate"] = dict(by_gate)
    side["gate_failures_by_gate"] = dict(fail_by_gate); side["max_retries_per_turn"] = MAX_RETRY
    rec.notes.append(f"generator {VERSION}{' gold-t1/1' if gold else ''}{' per-turn-gates/1' if per_turn else ''} tightener={json.dumps(tight)} caller={getattr(clients['caller'].p, 'profile', '?')} "
                     f"agent={getattr(clients['agent'].p, 'profile', '?')} retries={sum(1 for a in tgl)} by_gate={json.dumps(dict(by_gate))}")
    if failed: rec.status = "failed_per_turn"
    rec.runtime_decisions = rt.decisions
    rec.trace = _trace(sit, world, rt, sb, "V3", {k: v for k, v in clients.items() if v is not None}, rec, "").model_dump()
    from zen.validation.validators import CALLER_VIEW as _CVV        # heard-only/2 (amendment 8): the caller's own view is known to it
    side["caller_view"] = cview; _tok = _CVV.set(json.dumps(cview, ensure_ascii=False, default=str))
    try:
        _check(rec, world, sb)
    finally:
        _CVV.reset(_tok)
    from zen.engine.tool_integrity import private_terms
    side["private_terms"] = private_terms(json.dumps(cview, ensure_ascii=False))
    side["final_turns"] = final_turns(rec.trace)
    for b in Q:                                                 # beat-verify/2: reconcile event plants over the finished call
        if not b["done"] and b["kind"] in EVENT_BEATS and verify(b, "", rt.events, 0):
            b["done"] = True; b["turn"] = "post-call reconciliation"; b["verified_by"] = BEAT_VERIFY_VERSION
            LV.emit("decision", "engine", {"what": "beat_reconciled", "beat": b})
    side["dropped_beats"] = [b["kind"] for b in Q if not b["done"]]
    LV.emit("decision", "engine", {"what": "beats_final", "beats": Q, "dropped": side["dropped_beats"], "ended_by": ended_by, "per_turn_failed": failed})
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
