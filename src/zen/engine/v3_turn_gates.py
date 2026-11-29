"""per-turn-gates/1 (V3-T2, owner 2026-11-29). The EXISTING gate functions run on the call prefix after every generated turn; a turn
fails only on issues that were not already present before it (set difference on the prefix). No new gate logic: the only added checks are
the reference word cap / question-ending rate (agent_turn_function_reference_v1) and the caller drift check (owner item 4: the caller's
vehicle model and IDs must match its own world facts)."""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


@lru_cache(maxsize=1)
def reference() -> dict:
    """word cap = p90 of the most common agent turn function (multi_part); question rate = n-weighted q_end over all functions."""
    f = json.loads((ROOT / "registries/linguistic/agent_turn_function_reference_v1.json").read_text())["functions"]
    n = sum(v["n"] for v in f.values())
    top = max(f.values(), key=lambda v: v["n"])
    return {"word_cap": int(top["p90_words"]), "q_rate": round(sum(v["n"] * v["q_end"] for v in f.values()) / n, 3), "min_turns": 4,
            "source": "agent-turn-function-reference/1"}


def _dicts(events) -> list[dict]:
    return [e if isinstance(e, dict) else e.model_dump() for e in events]


def agent_gate_issues(events: list[dict], state: dict, prompt: str, language: str, private_terms: list[str], persona: str | None) -> dict[str, list[str]]:
    from zen.engine import tool_integrity as T
    from zen.engine.v2_gates import language_issues, script_issues
    from zen.registries.domain import load_tools
    tr = {"events": events}
    g = {"tool_schema": T.schema_issues(events, load_tools("automotive")) + T.duplicate_issues(events) + T.idempotency_issues(events)
                        + T.retry_key_issues(events),
         "arg_agreement": T.agreement_issues(events, state, prompt) + T.agreed_arg_issues(events),
         "claimed_success": T.claimed_success_issues(events),
         "result_fidelity": T.fidelity_issues(events) + T.field_issues(events) + T.unavailability_issues(events) + T.outcome_issues(events),
         "eta": T.eta_issues(events),
         "leaks": T.private_leak_issues(events, private_terms) + T.name_issues(events, state, persona, prompt),
         "script": script_issues(tr, language), "language": language_issues(tr, language),
         "turn_order": T.order_issues(events)}
    return {k: v for k, v in g.items() if v}


def rate_issues(agent_texts: list[str]) -> list[str]:
    """the newest agent turn against the reference: word cap, and the running question-ending share (after min_turns)."""
    ref = reference(); out = []
    t = agent_texts[-1].strip(); w = len(t.split())
    if w > ref["word_cap"]:
        out.append(f"the turn has {w} words; keep it to at most {ref['word_cap']} (one point per turn)")
    q = [x.strip().endswith("?") for x in agent_texts if x.strip()]
    if t.endswith("?") and len(q) >= ref["min_turns"] and sum(q) / len(q) > ref["q_rate"]:
        out.append(f"too many of your turns end in a question ({sum(q)}/{len(q)}); this turn should not end with a question")
    return out


def new_issues(before: dict[str, list[str]], after: dict[str, list[str]]) -> dict[str, list[str]]:
    out = {}
    for k, v in after.items():
        n = [x for x in v if x not in set(before.get(k) or [])]
        if n: out[k] = n
    return out


ID = re.compile(r"\b[A-Z]{2,6}[-\s]?\d{3,}\b")


PLANTED_ID_BEATS = {"stt_confusion", "ambiguous_value"}   # caller-drift/2: a planted turn may carry a deliberately wrong/unsure id
CORRECTION = re.compile(r"नहीं नहीं|नहीं,? (?:सॉरी|sorry)|sorry|सॉरी|माफ़|मतलब|i mean|no no|illa illa|இல்ல இல்ல|இல்ல,|அதாவது|"
                        r"కాదు కాదు|ಅಲ್ಲ ಅಲ್ಲ|അല്ല അല്ല|नाही नाही", re.I)


def caller_drift(utt: str, view_text: str, cars: list[str], beat: dict | None = None, marker: str | None = None) -> list[str]:
    """the caller's statements match its world facts: a car model it names must be in its view; an ID it says must be in its view.
    caller-drift/2 (GOLD-T1b diagnosis, P2001-001): an id said on a planted stt_confusion / ambiguous_value turn is exempt, and so is
    a wrong id the caller corrects in the same turn (a correction marker, then an id of its own) on a self_correction beat."""
    out = []; v = view_text.lower(); vc = re.sub(r"[\s-]", "", view_text.upper())
    for c in cars:
        if re.search(rf"\b{re.escape(c)}\b", utt, re.I) and c.lower() not in v:
            out.append(f"you mentioned a {c}, but your car is the one in your situation")
    kind = (beat or {}).get("kind")
    if kind in PLANTED_ID_BEATS:
        return out
    own = lambda x: re.sub(r"[\s-]", "", x.upper()) in vc
    for mt in ID.finditer(utt or ""):
        m = mt.group(0)
        if own(m): continue
        if kind == "self_correction":
            rest = (utt or "")[mt.end():]; cm = (re.search(re.escape(marker), rest) if marker else None) or CORRECTION.search(rest)
            if cm and any(own(x) for x in ID.findall(rest[cm.end():])): continue
        out.append(f"you said '{m}', which is not one of your own numbers; use the numbers from your situation")
    return out


# ------------------------------------------------------------------------------------------------ GOLD-T1 (owner 2026-11-29)
def caller_view_for_drift(view_text: str, initial_state: dict, agent_texts: list[str]) -> str:
    """drift-view/2: the V3-T2 false positive (the caller's own car missing from the view text) is fixed by adding the caller's own
    records (world.initial_state: its car, ids) to the comparison set; an id the agent has already said may be repeated."""
    return view_text + "\n" + json.dumps(initial_state, ensure_ascii=False, default=str) + "\n" + "\n".join(agent_texts)


Q_SOFT = 0.35
NUM = re.compile(r"\d+(?:[.,:]\d+)*")
WAITS = re.compile(r"confirm|sahi hai|सही है|ठीक है\?|correct|बताइए|बताएं|bataiye|batayein|number|नंबर|नम्बर|id\b|registration|booking|"
                   r"नाम|date|तारीख|time|समय|பேர்|பெயர்|நம்பர்|சொல்லுங்க|சரியா|ஓகேவா|தேதி|நேரம்", re.I)


def function_cap(text: str, after_tool: bool, is_last: bool) -> tuple[str, int]:
    """the reference p90 for this turn's function (turn-function/1); tool_result and unknown functions use multi_part."""
    from zen.evaluation.turn_function import classify
    f = json.loads((ROOT / "registries/linguistic/agent_turn_function_reference_v1.json").read_text())["functions"]
    fn = classify(text, after_tool, is_last); ref = f.get(fn) or f["multi_part"]
    return fn, int(ref["p90_words"])


def tighten_reason(text: str, prior_texts: list[str], after_tool: bool, is_last: bool) -> str | None:
    """style-tightener/1 trigger: above the p90 for its turn function, or a question ending while the running question share is > 0.35
    and the agent is not waiting for a confirmation or a missing value. Never a hard gate."""
    t = text.strip(); fn, cap = function_cap(t, after_tool, is_last); w = len(t.split())
    if w > cap:
        return f"length: {w} words > p90 {cap} for '{fn}'"
    q = [x.strip().endswith("?") for x in prior_texts + [t] if x.strip()]
    if t.endswith("?") and q and sum(q) / len(q) > Q_SOFT and fn not in ("consent", "clarification") and not WAITS.search(t.split("?")[-2][-80:] if "?" in t else t):
        return f"question: running share {sum(q)}/{len(q)} > {Q_SOFT} and the turn is not waiting for a confirmation or value"
    return None


def facts(text: str) -> list[str]:
    """numbers, dates, ids (sorted multiset) that a rewrite must keep identical."""
    return sorted(NUM.findall(text or "") + [re.sub(r"[\s-]", "", m.upper()) for m in ID.findall(text or "")])


# ------------------------------------------------------------------------------------------------ GOLD-T1b (owner 2026-11-29)
# End-of-call checks moved into the per-turn gate (the end-of-call versions still run as a backstop). Each looks only at the NEWEST
# agent turn (the events after the previous agent_generated), so a turn fails only on what it introduced.
SENT = re.compile(r"[^.!?।]+[.!?।]?")
STATUS_CLAIM = re.compile(r"\b(approved|dispatched|booked|confirmed|waived|refunded|delivered|ready|completed|cancelled|canceled|"
                          r"rescheduled|escalated|repaired|replaced|shipped|paid|resolved)\b", re.I)
NEG = re.compile(r"\b(no|not|never|yet to|pending|will|shall|can|could|would|should|kya|क्या)\b|नहीं|नही|இல்ல|முடியாது", re.I)


def _turn_slice(events: list[dict]) -> tuple[int, list[dict]]:
    """index of the newest agent_generated and the events of its turn (tool calls/results since the previous agent speech)."""
    k = max((i for i, e in enumerate(events) if e.get("type") == "agent_generated"), default=-1)
    j = max((i for i, e in enumerate(events[:k]) if e.get("type") == "agent_generated"), default=-1)
    return k, events[j + 1:k + 1]


def promise_turn_issues(events: list[dict]) -> list[str]:
    """A1 per turn: a promise to SEND something needs a send_document / send_quotation call in the same turn."""
    from zen.engine.v2_gates import PROMISE_TOOLS, send_promise_clauses
    k, turn = _turn_slice(events)
    if k < 0: return []
    t = events[k].get("raw_text") or ""
    if not send_promise_clauses(t):              # promise/4: "quotation அனுப்பட்டுமா?" (shall I send?) is an offer, not a promise
        return []
    called = {e.get("tool_name") for e in turn if e.get("type") == "tool_call"}
    ok = {e.get("tool_name") for e in turn if e.get("type") == "tool_result"}
    if called & PROMISE_TOOLS["send"] and ok & PROMISE_TOOLS["send"]:
        return []
    return [f"{events[k]['id']}: this turn promises to send something but makes no successful send_document / send_quotation call in "
            "the same turn; send it now with the tool, or do not promise it"]


def authority_turn_issues(events: list[dict], state: dict) -> list[str]:
    """G1 per turn: a value only the customer said is not presented as verified unless a tool confirmed it."""
    from zen.engine.v2_gates import authority_issues
    k, _ = _turn_slice(events)
    if k < 0: return []
    return [x + "; do not call a value verified unless a tool result confirmed it" for x in
            authority_issues({"events": events, "initial_state": state}) if x.startswith(f"{events[k]['id']}:")]


def unreturned_issues(events: list[dict], state: dict, prompt: str) -> list[str]:
    """unreturned-outcome/1 (code check): every number/time (2+ digits) and every completed-status word the newest agent turn states
    must appear in a tool result or the agent-visible records (initial state, system prompt). A value the caller said may be read back
    (G1 authority governs whether it is presented as verified); a derived total of returned values is grounded."""
    from zen.validation.validators import _derived_from
    k, _ = _turn_slice(events)
    if k < 0: return []
    t = events[k].get("raw_text") or ""
    rec = json.dumps(state, ensure_ascii=False, default=str) + (prompt or "")
    rec += json.dumps([e.get("result") for e in events[:k] if e.get("type") == "tool_result"], ensure_ascii=False, default=str)
    rec += json.dumps([e.get("error") for e in events[:k] if e.get("type") == "tool_error"], ensure_ascii=False, default=str)
    heard = " ".join((e.get("text") or e.get("reference_text") or "") for e in events[:k] if e.get("type") in ("stt_final", "customer_speech"))
    norm = lambda x: re.sub(r"[\s,]", "", x)
    rn, hn = norm(rec), norm(heard); out = []
    for n in dict.fromkeys(re.findall(r"\d[\d,]*(?:[.:]\d+)?", t)):
        c = n.replace(",", "").rstrip(".")
        if len(re.sub(r"\D", "", c)) < 2 or c in rn or c in hn: continue
        if ":" in c and (c.split(":")[0].lstrip("0") or "0") in rn: continue          # 15:00 vs "15" / slot "15:00-16:00"
        if _derived_from(c.split(".")[0], rec + heard): continue
        out.append(f"{events[k]['id']}: states {n}, which no tool returned and the records do not contain; say only returned values")
    low = rec.lower()
    for s in SENT.findall(t):
        if s.rstrip().endswith("?") or NEG.search(s): continue
        for w in dict.fromkeys(m.lower() for m in STATUS_CLAIM.findall(s)):
            if w not in low and not (w == "booked" and "confirmed" in low) and not (w == "confirmed" and "booked" in low):
                out.append(f"{events[k]['id']}: says '{w}', but no tool result returned that status; say only what the tool returned")
    return out


def _norm_sent(s: str) -> str:
    return re.sub(r"[^\w\s]", "", s.lower()).split() and " ".join(re.sub(r"[^\w\s]", " ", s.lower()).split())


def repeated_line_issues(events: list[dict]) -> list[str]:
    """S3 per turn: no exact repeat (normalised) of an earlier agent sentence of 4+ words."""
    k, _ = _turn_slice(events)
    if k < 0: return []
    prev = {_norm_sent(s) for e in events[:k] if e.get("type") == "agent_generated" for s in SENT.findall(e.get("raw_text") or "")}
    out = []
    for s in SENT.findall(events[k].get("raw_text") or ""):
        n = _norm_sent(s)
        if n and len(n.split()) >= 4 and n in prev:
            out.append(f"{events[k]['id']}: repeats an earlier sentence of yours word for word; say something new or move the call on")
            break
    return out


def gold_turn_issues(events: list[dict], state: dict, prompt: str) -> dict[str, list[str]]:
    g = {"promise": promise_turn_issues(events), "authority": authority_turn_issues(events, state),
         "unreturned_outcome": unreturned_issues(events, state, prompt), "repeated_line": repeated_line_issues(events)}
    return {k: v for k, v in g.items() if v}


def close_blocked(ended: bool, pending_beat: dict | None, drop_planned: bool, generic: set) -> list[str]:
    """early-ending/1: the agent may not close the call while a planned beat or plant is still pending."""
    if ended and pending_beat and not drop_planned and pending_beat.get("kind") not in generic:
        return ["do not close the call yet: the customer still has something to raise; ask if there is anything else, and do not end the call"]
    return []
