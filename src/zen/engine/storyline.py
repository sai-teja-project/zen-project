"""storyline/1 (owner-approved design, docs/DESIGN_STORYLINE.md, 2026-11-27). Replaces forced plants.

The planner turns a call's plants into a short ordered storyline of natural mishaps; the author writes the whole call around it from
the first draft. No caller line and no tool call is inserted by code. Code only transforms: the STT channel on every caller turn
(the author never writes `recognised`), the planned confusion on the turn the author tags with the confusion's step, and tool
faults on the author's own call of that tool (sandbox fault plan, occurrence 1). Items come only from code discovery on the finished
call (designed_items.locate/derive); a step the author did not realise is simply absent (plant-drop/1).

Planner: one small request (author family). Its output is validated by code; on any failure a deterministic code storyline is used
(recorded as `source: code_fallback`), so the planner can never block a call."""
from __future__ import annotations

import hashlib
import json
import re
from typing import Any

VERSION = "storyline/1"
KINDS = {"value_in_fragments", "stt_confusion", "tool_fault", "barge_in", "silence", "line_drop", "temporal_request", "ambiguous_value",
         "language_switch", "bridge_word", "gives_key_early", "gives_arguments", "noise", "self_correction", "retry", "filler_wait"}
# plant kind -> storyline step kind (design section 5)
MAP = {"stt_confusion": "stt_confusion", "tool_fault": "tool_fault", "call_event:barge_in": "barge_in", "call_event:no_input": "silence",
       "caller_act:temporal_expression": "temporal_request", "caller_act:ambiguous_value": "ambiguous_value", "caller_act:bridge_word": "bridge_word",
       "caller_act:gives_key": "gives_key_early", "caller_act:gives_arguments": "gives_arguments", "caller_act:language_switch": "language_switch"}
TEXT = {   # how each step is told to the author (behaviour, never an exact line)
    "value_in_fragments": "the customer gives the {slot} in {fragments} pieces across one turn (pauses, \"...\" between pieces), as people read from a slip",
    "stt_confusion": "the agent's recogniser mishears the value the customer gives at step {on}; the system applies the error (you write what was SAID; the agent then knows only what it heard and must catch it: read it back, or the lookup fails)",
    "tool_fault": "the agent's own {tool} call fails: the system makes it {fault}; the agent says it is checking ({wait}), then retries once or tells the customer honestly",
    "barge_in": "the customer cuts the agent off while it is {during} (mark that customer turn mode \"interrupt\" with interrupt_after_words; the agent turn before it is longer than one sentence)",
    "silence": "the customer goes quiet for about {seconds} seconds after an agent question (a customer turn with mode \"silent\"); the agent checks the line",
    "line_drop": "the line drops {after}: the call ends there (ended_by \"line_drop\"), no goodbye",
    "temporal_request": "the customer asks for a time in relative words ({temporal}), and the agent turns it into a date",
    "ambiguous_value": "the customer is unsure of the {slot} and gives two possible values; the agent asks which one before acting",
    "bridge_word": "the customer answers one of the agent's questions with a single English word or a name; the agent continues in the call's language",
    "gives_key_early": "the customer volunteers the {slot} before the agent asks for it",
    "gives_arguments": "the customer gives the details the next lookup or action needs in one go, unprompted",
    "language_switch": "the customer switches language for a while ({to}); the agent follows the convention",
    "noise": "background noise swallows part of one customer turn (write [noise] where words are lost; a cut-off word ends with a hyphen)",
    "self_correction": "the customer corrects one {sc_kind} they just said, mid-turn, in the call language's own words (once in the whole call)",
    "retry": "after the failure the agent retries the same call once",
    "filler_wait": "while a lookup runs the agent fills the wait in one short line",
}


# L1/L4: examples in the call language only (input check 4.5a)
TEMPORAL_EX = {"hi-IN": "\"kal shaam\", \"agle Somvar\"", "ta-IN": "\"நாளைக்கு மதியம்\", \"அடுத்த திங்கள்\""}
WAIT_EX = {"hi-IN": "\"ek second\", \"abhi check kar rahi hoon\"", "ta-IN": "\"ஒரு நிமிஷம்\", \"செக் பண்றேன்\""}
SC_KINDS = ["number", "date", "name", "place"]                  # owner 2026-11-28
SC_RATE = 0.15                                                  # self-correction-rate/1 (owner 2026-11-28): production rate, at most 15% of calls          # self-correction/2 (owner review 2026-11-28): the kind varies per call
SC_ROMAN = {"hi-IN": ["nahi nahi", "matlab", "arre nahi"], "ta-IN": ["illa illa", "illai", "athaavathu"]}


def self_correction(plan: dict, language: str) -> dict:
    """The one self-correction of this call: its kind (seeded per call) and a marker from the call language's own forms."""
    import hashlib, yaml
    from pathlib import Path
    h = int(hashlib.sha256(f"{plan.get('plan_id')}|self-correction".encode()).hexdigest()[:8], 16)
    f = Path(__file__).resolve().parents[3] / f"registries/languages/{language}.yaml"
    native = (yaml.safe_load(f.read_text()) or {}).get("self_correction_markers") or [] if f.exists() else []
    pool = [m for m in list(native) + SC_ROMAN.get(language, []) if m.lower() != "sorry"] or ["no no"]
    return {"kind": SC_KINDS[h % len(SC_KINDS)], "marker": pool[(h // 7) % len(pool)],
            "allowed": (int(hashlib.sha256(f"{plan.get('plan_id')}|sc-rate".encode()).hexdigest()[:8], 16) % 10000) / 10000 < SC_RATE}


def apply_sc_rate(sl: dict, plan: dict, language: str) -> dict:
    """self-correction-rate/1: the self_correction step is kept only in the calls drawn for it (<= 15%); else removed (steps renumbered,
    stt_confusion references remapped). A drawn call without one gets one (its kind varied)."""
    sc = self_correction(plan, language); sl["self_correction"] = sc
    steps = sl.get("steps") or []
    if not sc["allowed"]:
        keep = [x for x in steps if x.get("kind") != "self_correction"]
        remap = {x["k"]: i for i, x in enumerate(keep, 1)}
        for x in keep:
            if isinstance(x.get("on"), dict) and x["on"].get("step") in remap: x["on"] = {**x["on"], "step": remap[x["on"]["step"]]}
            x["k"] = remap[x["k"]]
        sl["steps"] = keep
    elif not any(x.get("kind") == "self_correction" for x in steps) and len(steps) < 7:
        steps.append({"kind": "self_correction", "plant": None, "k": len(steps) + 1})
    return sl


FILLER_EX = {"hi-IN": "\"matlab\", \"woh\"", "ta-IN": "\"அது வந்து\", \"அப்புறம்\""}


def _seed(plan: dict) -> int:
    return int(hashlib.sha256(str(plan.get("plan_id")).encode()).hexdigest()[:8], 16)


def _kind_of(cond: str) -> str:
    k, _, arg = cond.partition(":")
    if k in ("stt_confusion", "tool_fault"): return k
    if cond.startswith("caller_act:ambiguous_value"): return "caller_act:ambiguous_value"
    return cond


def code_storyline(plan: dict) -> dict:
    """Deterministic fallback (no model): one step per plant, in a natural order, plus one ordinary mishap."""
    order = ["gives_key_early", "value_in_fragments", "stt_confusion", "ambiguous_value", "gives_arguments", "tool_fault", "filler_wait",
             "temporal_request", "bridge_word", "language_switch", "barge_in", "silence", "line_drop"]
    steps = []
    for c in plan.get("conditions") or []:
        kind = MAP.get(_kind_of(c["condition"]))
        if not kind: continue
        s = {"kind": kind, "plant": c["condition"], "sub_axis_hint": c.get("sub_axis")}
        arg = c["condition"].partition(":")[2]
        if kind == "stt_confusion":
            steps.append({"kind": "value_in_fragments", "slot": arg, "fragments": 2, "plant": None})
            s.update({"slot": arg, "on": None})
        if kind == "tool_fault": s.update({"tool": arg, "fault": c.get("fault_type") or "http_500"})
        if kind in ("gives_key_early", "ambiguous_value"): s["slot"] = (c.get("slot") or arg.split(":")[-1] or "booking number").replace("_", " ")
        if kind == "barge_in": s["during"] = "reading back details"
        if kind == "silence": s["seconds"] = 6
        steps.append(s)
    if len(steps) < 3:
        steps.append({"kind": "noise", "plant": None})
    steps.sort(key=lambda s: order.index(s["kind"]) if s["kind"] in order else 99)
    for k, s in enumerate(steps, 1): s["k"] = k
    for s in steps:
        if s["kind"] == "stt_confusion":
            frag = next((x for x in steps if x["kind"] == "value_in_fragments" and x.get("slot") == s.get("slot")), None)
            s["on"] = {"step": frag["k"], "fragment": 2} if frag else None
    return {"version": VERSION, "plan_id": plan.get("plan_id"), "source": "code_fallback", "steps": steps[:7], "ending": "line_drop" if any(s["kind"] == "line_drop" for s in steps) else "natural"}


PLANNER = """You plan ONE realistic phone call for a benchmark of Indian car-dealership voice agents. Turn the planned mishaps into a short
ordered STORYLINE of 3-7 natural steps (what goes wrong, in order). Do not write any dialogue lines. Allowed step kinds:
{kinds}. Every planned mishap below must appear as a step of its mapped kind (keep its "plant" field). You may add at most two
ordinary mishaps (noise, self_correction, filler_wait, value_in_fragments) when they make the call more natural.
An stt_confusion step names the step whose value is misheard: "on": {{"step": <k of a value step>, "fragment": <1|2>}}.

Call: {lang}, {direction}, about: {flow}. Customer: {persona}. Region: {region}.
Planned mishaps (kind -> mapped step kind): {plants}

Return ONLY JSON: {{"steps": [{{"k": 1, "kind": "...", "plant": "<plant or null>", "slot": "...", "tool": "...", "fault": "...",
"during": "...", "seconds": 6, "after": "...", "on": {{"step": 1, "fragment": 2}}}}], "ending": "natural" | "line_drop"}}
(only the fields a step needs)."""


def validate(sl: dict, plan: dict) -> list[str]:
    out = []
    st = sl.get("steps") if isinstance(sl, dict) else None
    if not isinstance(st, list) or not 1 <= len(st) <= 7: return ["steps: 1-7 steps required"]
    ks = [s.get("k") for s in st]
    if ks != list(range(1, len(st) + 1)): out.append("steps must be numbered 1..n in order")
    for s in st:
        if s.get("kind") not in KINDS: out.append(f"unknown step kind {s.get('kind')!r}")
    if sum(1 for s in st if s.get("kind") == "self_correction") > 1: out.append("at most one self_correction step per call")
    for s in st:
        if s.get("kind") == "stt_confusion":
            on = s.get("on") or {}
            if not isinstance(on, dict) or on.get("step") not in ks or (on.get("step") or 0) >= s.get("k", 0): out.append("stt_confusion must name an EARLIER value step")
        if s.get("kind") == "line_drop" and s is not st[-1]: out.append("line_drop must be the last step")
    want = {c["condition"]: MAP.get(_kind_of(c["condition"])) for c in plan.get("conditions") or [] if MAP.get(_kind_of(c["condition"]))}
    for p, kind in want.items():
        if not any(s.get("plant") == p and s.get("kind") == kind for s in st): out.append(f"plant {p} has no {kind} step")
    return out


async def make(plan: dict, sit, client) -> dict:
    """planner request -> validated storyline; any failure -> deterministic code storyline."""
    import os as _os
    if client is None or _os.environ.get("ZEN_STORYLINE_CODE") == "1":   # A/B arms: the same deterministic storyline in both arms
        return apply_sc_rate(code_storyline(plan), plan, plan.get("language") or "hi-IN")
    from zen.providers.base import LLMRequest, Message
    per = plan.get("persona") or {}; fu = plan.get("frame_unit") or {}
    plants = {c["condition"]: MAP.get(_kind_of(c["condition"])) for c in plan.get("conditions") or [] if MAP.get(_kind_of(c["condition"]))}
    msg = PLANNER.format(kinds=", ".join(sorted(KINDS)), lang=plan.get("language"), direction=plan.get("direction"), flow=fu.get("flow") or sit.id,
                         persona=", ".join(f"{k}={v}" for k, v in per.items() if k in ("name", "gender", "age_band", "occupation", "city")) or "ordinary customer",
                         region=(per.get("city") or ""), plants=json.dumps(plants, ensure_ascii=False))
    try:
        r = await client.complete(LLMRequest(system="You plan realistic phone calls. Output JSON only.", messages=[Message(role="user", content=msg)],
                                             stage="storyline_planner", max_tokens=1500, metadata={"ref": f"storyline-{plan.get('plan_id')}"}))
        t = r.text or ""; i = t.find("{")
        sl = json.JSONDecoder().raw_decode(t[i:])[0] if i >= 0 else {}
        bad = validate(sl, plan)
        if bad:
            fb = apply_sc_rate(code_storyline(plan), plan, plan.get("language") or "hi-IN"); fb["planner_rejected"] = bad[:4]; return fb
        return apply_sc_rate({"version": VERSION, "plan_id": plan.get("plan_id"), "source": "planner", "steps": sl["steps"], "ending": sl.get("ending") or "natural"}, plan, plan.get("language") or "hi-IN")
    except Exception as e:  # noqa: BLE001 - the planner never blocks a call
        fb = apply_sc_rate(code_storyline(plan), plan, plan.get("language") or "hi-IN"); fb["planner_error"] = str(e)[:200]; return fb


def block(sl: dict, language: str) -> str:
    """the storyline as private author context (behaviour, never exact lines)."""
    L = []; sc = sl.get("self_correction") or self_correction({"plan_id": sl.get("plan_id")}, language)
    for s in sl.get("steps") or []:
        tpl = TEXT.get(s["kind"], s["kind"])
        try:
            txt = tpl.format(slot=s.get("slot") or "number", fragments=s.get("fragments") or 2, on=(s.get("on") or {}).get("step"), tool=s.get("tool") or "lookup",
                             fault={"http_500": "fail (server error)", "timeout_before_commit": "time out", "http_4xx_reason": "fail with a reason",
                                    "empty_result": "return nothing", "partial_result": "return partial data", "schema_mismatch": "return malformed data"}.get(s.get("fault"), "fail"),
                             during=s.get("during") or "reading back details", seconds=s.get("seconds") or 6, after=("after " + s["after"]) if s.get("after") else "near the end",
                             to=s.get("to") or "English", temporal=TEMPORAL_EX.get(language, TEMPORAL_EX["hi-IN"]), wait=WAIT_EX.get(language, WAIT_EX["hi-IN"]),
                             sc_kind=sc["kind"], sc_marker=sc["marker"])
        except (KeyError, IndexError):
            txt = tpl
        L.append(f"{s['k']}. {txt}")
    return ("\n\nSTORYLINE OF THIS CALL (private author context; write the WHOLE call around it from the first line, in this order; "
            "no line is given to you, every word is yours):\n" + "\n".join(L) +
            "\nMark each customer turn that realises a step with \"step\": <k> (the system uses the mark; it is not spoken). A customer turn may be "
            "written as \"fragments\": [\"...\", \"...\"] (pieces with pauses) instead of one \"said\". Do NOT write \"recognised\" or \"stt_error\": "
            "the system's recogniser produces what the agent hears. Fillers (" + FILLER_EX.get(language, FILLER_EX["hi-IN"]) + ") appear in some caller turns, as in real calls. " +
            ("Exactly one self-correction (the step above); no other." if any(x.get("kind") == "self_correction" for x in sl.get("steps") or [])
             else "NO self-correction in this call: the customer never corrects a number, date, name or place they said.") + "; the agent fills a tool wait with one short line (" + WAIT_EX.get(language, WAIT_EX["hi-IN"]) + ").")


def bind(turns: list[dict], plan: dict, sl: dict) -> dict:
    """after authoring (and after every repair): flatten fragments into `said`, drop authored recognition, and bind each plant to the
    customer turn the author marked with its step (caller_turn, 1-based). Unmarked plants keep caller_turn 1 (discovery decides)."""
    cust = 0; step_turn: dict[int, int] = {}; frag_of: dict[int, list[str]] = {}
    for t in turns:
        if t.get("speaker") != "customer": continue
        cust += 1
        if isinstance(t.get("fragments"), list) and t["fragments"]:
            frag_of[cust] = [str(x) for x in t["fragments"]]
            t["said"] = " ... ".join(frag_of[cust])
        t.pop("recognised", None); t.pop("stt_error", None)
        st = t.get("step")
        for k in (st if isinstance(st, list) else [st]):
            if isinstance(k, int) and k not in step_turn: step_turn[k] = cust
    by_plant = {s.get("plant"): s for s in sl.get("steps") or [] if s.get("plant")}
    bound = {}
    for c in plan.get("conditions") or []:
        s = by_plant.get(c["condition"])
        if not s: continue
        k = (s.get("on") or {}).get("step") if s["kind"] == "stt_confusion" else s["k"]
        n = step_turn.get(k)
        if s["kind"] == "stt_confusion" and n is None: n = step_turn.get(s["k"])
        if n: c["caller_turn"] = n
        else: c.setdefault("caller_turn", 1)
        bound[c["condition"]] = {"step": s["k"], "customer_turn": n, "fragment": (s.get("on") or {}).get("fragment")}
    return {"step_turn": step_turn, "fragments": frag_of, "bound": bound}
