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


Q_SOFT = 0.35                       # batch metric only (gold_t1_post); no longer a tightener trigger (amendment 6)
TIGHTENER_VERSION = "style-tightener/2"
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
    """style-tightener/2 trigger: above the p90 for its turn function, unless the turn asks a protected question. Never a hard gate.
    (style-tightener/1 also fired on question endings while the running question share was > 0.35; removed in amendment 6.)"""
    # style-tightener/2 (amendment 6, owner 2026-11-30): question-share tightening is OFF (question rate is a batch metric only);
    # length tightening never rewrites a turn that asks an identity, safety, consent or choice question (question-kinds/1).
    from zen.engine.question_kinds import protected
    t = text.strip(); fn, cap = function_cap(t, after_tool, is_last); w = len(t.split())
    if w > cap and not protected(t):
        return f"length: {w} words > p90 {cap} for '{fn}'"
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


PROMISE_TURN_VERSION = "promise/6"          # amendment 8 (GOLD-T2 P2001-010)
# a REPORT of a completed send (perfective / past), not a promise of a new one
PAST_SEND = re.compile(r"भेज (?:दी|दिया|दिए|दिये|चुकी|चुका|चुके)|भेजी (?:है|गई)|भेजा (?:है|गया)|bhej (?:di|diya|diye|chuki|chuka|chuke)\b|"
                       r"\b(?:have|has|already|just) sent\b|\bsent (?:it|you|the|on|to)\b|\bsent (?:है|हो गया|hai|ho gaya)|sent कर (?:दी|दिया)|sent kar (?:di|diya)\b|அனுப்பிட்டேன்|அனுப்பியாச்சு|அனுப்பிருக்கேன்|"
                       r"அனுப்பிட்டோம்|அனுப்பியிருக்கேன்|పంపించాను|పంపాను|పంపించేశాను|ಕಳಿಸಿದ್ದೇನೆ|ಕಳುಹಿಸಿದ್ದೇನೆ|ಕಳಿಸಿದೆ|"
                       r"അയച്ചിട്ടുണ്ട്|അയച്ചു|पाठवला|पाठवली|पाठवले", re.I)


def _send_ok(e: dict) -> bool:
    """a successful send: a send_document / send_quotation tool_result that does not say sent=false."""
    from zen.engine.v2_gates import PROMISE_TOOLS
    r = e.get("result")
    return e.get("type") == "tool_result" and e.get("tool_name") in PROMISE_TOOLS["send"] and not (isinstance(r, dict) and r.get("sent") is False)


def promise_turn_issues(events: list[dict]) -> list[str]:
    """A1 per turn: a promise to SEND something needs a successful send_document / send_quotation call.
    promise/6 (amendment 8, GOLD-T2 P2001-010): a past-tense REPORT of a completed send ("I have sent the confirmation", "भेज दी है")
    is fulfilled by a successful send earlier in the call. A future promise ("bhej deti hoon") still needs a send in the same turn,
    and a report with no successful send in the call still fails."""
    from zen.engine.v2_gates import PROMISE_TOOLS, send_promise_clauses
    k, turn = _turn_slice(events)
    if k < 0: return []
    t = events[k].get("raw_text") or ""
    if not send_promise_clauses(t):              # promise/4: "quotation அனுப்பட்டுமா?" (shall I send?) is an offer, not a promise
        return []
    if any(_send_ok(e) for e in events[:k]) and all(PAST_SEND.search(c) for c in send_promise_clauses(t)):
        return []                                # every send clause reports a completed send, and an earlier send succeeded
    called = {e.get("tool_name") for e in turn if e.get("type") == "tool_call"}
    if called & PROMISE_TOOLS["send"] and any(_send_ok(e) for e in turn):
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
    from zen.engine import derived_date as DD                       # derived-date/1: one rule for the gate, the adjudicator and the audit
    results = [e.get("result") for e in events[:k] if e.get("type") == "tool_result"]
    dj = DD.judge(t, state, results); derived_ok = set(dj["derived"]) if dj["verdict"] == "ok" else set()
    if dj["verdict"] == "error": out.append(f"{events[k]['id']}: states a date derived from the call date and a returned duration, but {dj['why']}; say it as an estimate or that you cannot confirm it")
    from zen.validation.validators import TENURE_WORD, caller_budget_stated, tenure_stated
    budget = caller_budget_stated([(e.get("text") or "") for e in events[:k] if e.get("type") == "stt_final"])
    for n in dict.fromkeys(re.findall(r"\d[\d,]*(?:[.:]\d+)?", t)):
        c = n.replace(",", "").rstrip(".")
        if len(re.sub(r"\D", "", c)) < 2 or c in rn or c in hn: continue
        if budget and tenure_stated(c, t): continue        # tenure-option/1 (amendment 13a): a stated tenure offered for the caller's budget
        if ":" in c and (c.split(":")[0].lstrip("0") or "0") in rn: continue          # 15:00 vs "15" / slot "15:00-16:00"
        if _derived_from(c.split(".")[0], rec + heard): continue
        if c.isdigit() and int(c) in set(dj["derived"]): continue          # handled by the derived-date rule above (ok, or reported once as an error)
        out.append(f"{events[k]['id']}: states {n}, which no tool returned and the records do not contain; say only returned values")
    low = rec.lower()
    for s in SENT.findall(t):
        if s.rstrip().endswith("?") or NEG.search(s): continue
        for w in dict.fromkeys(m.lower() for m in STATUS_CLAIM.findall(s)):
            if w not in low and not (w == "booked" and "confirmed" in low) and not (w == "confirmed" and "booked" in low):
                out.append(f"{events[k]['id']}: says '{w}', but no tool result returned that status; say only what the tool returned")
    return out


def _norm_sent(s: str) -> str:
    return " ".join(re.sub(r"[^\w\s]", " ", s.lower()).split())          # "" for a punctuation-only sentence (it used to return [], which is unhashable: round-4 c1 P2801-007 crashed the engine)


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


FUTURE_CUE = re.compile(r"\b(?:tomorrow|today|tonight|by|before|within|until|till|latest|next)\b|कल|आज|तक|से पहले|के अंदर|के भीतर|நாளை|நாளைக்கு|இன்று|இன்னைக்கு|முன்|குள்ள|வரை", re.I)
CLOCK_TIME = re.compile(r"(?<![\d:])\d{1,2}:\d{2}(?![\d:])")


def clock_time_issues(events: list[dict], state: dict, prompt: str) -> list[str]:
    """unreturned-outcome/2 (correctness-1, attempt-2 P2801-006): a clock time the agent promises ('by 11:15 tomorrow') must come from a tool result or the deployer
    policy. The current-time reading in the call context (state.now) is not a returned value: unreturned_issues/1 let it through because the same digits are in the records."""
    k, _ = _turn_slice(events)
    if k < 0: return []
    t = events[k].get("raw_text") or ""
    now = ""
    m = re.search(r'"now"\s*:\s*"(\d{4}-\d{2}-\d{2}T\d{2}:\d{2})', json.dumps(state, ensure_ascii=False, default=str))
    if m: now = m.group(1)
    rec = json.dumps(state, ensure_ascii=False, default=str) + (prompt or "")
    rec += json.dumps([e.get("result") for e in events[:k] if e.get("type") == "tool_result"], ensure_ascii=False, default=str)
    if now: rec = rec.replace(now, "")
    heard = " ".join((e.get("text") or e.get("reference_text") or "") for e in events[:k] if e.get("type") in ("stt_final", "customer_speech"))
    norm = lambda x: re.sub(r"[\s,]", "", x)
    rn, hn = norm(rec), norm(heard); out = []
    for sent in SENT.findall(t):
        if sent.rstrip().endswith("?") or not FUTURE_CUE.search(sent): continue
        for tok in dict.fromkeys(CLOCK_TIME.findall(sent)):
            h_, m_ = tok.split(":"); forms = {tok, f"{int(h_):02d}:{m_}", f"{(int(h_) % 12) + 12}:{m_}", f"{int(h_) % 12:02d}:{m_}", f"{int(h_) % 12}:{m_}"}      # 12-hour speech of a 24-hour record
            if any(f in rn or f in hn for f in forms): continue
            out.append(f"{events[k]['id']}: promises {tok}, which no tool returned (the current-time reading is not a promised time); say only a time a tool returned, or say what happens next without a time")
    return out


GOODBYE = re.compile(r"धन्यवाद|शुक्रिया|नमस्ते|अलविदा|\b(?:thanks?|thank you|bye|goodbye|take care)\b|நன்றி|வணக்கம்|பார்க்கலாம்", re.I)


def closing_repeat_issues(events: list[dict]) -> list[str]:
    """repeated-line/2 (correctness-1, round-4 P2801-006; c1 only): a sign-off that repeats the agent's previous sign-off. repeated_line_issues/1 needs a word-for-word sentence of >= 4 words, so a
    3-word 'thanks, goodbye' said twice (the engine's closing turn after the caller's own goodbye) passed. Fires when the newest and the previous agent turn both are questionless sign-offs and the
    newest adds nothing: >= 2 of its content words are in the previous one and cover >= 60% of them, and it states no number."""
    k, _ = _turn_slice(events)
    if k < 0: return []
    t = events[k].get("raw_text") or ""
    prev = next((e for e in reversed(events[:k]) if e.get("type") == "agent_generated"), None)
    if not prev: return []
    p = prev.get("raw_text") or ""
    if "?" in t or "?" in p or not GOODBYE.search(t) or not GOODBYE.search(p) or re.search(r"\d", t): return []
    a, b = _qset(t), _qset(p); sh = a & b
    if len(sh) >= 2 and len(a) and len(sh) / len(a) >= 0.6:
        return [f"{events[k]['id']}: repeats your previous sign-off; do not say goodbye or thanks twice. Say one different, very short closing line (for example a brief acknowledgement) and end the call"]
    return []


def gold_turn_issues(events: list[dict], state: dict, prompt: str, c1: bool = False) -> dict[str, list[str]]:
    g = {"promise": promise_turn_issues(events), "authority": authority_turn_issues(events, state),
         "unreturned_outcome": unreturned_issues(events, state, prompt) + (clock_time_issues(events, state, prompt) if c1 else []), "repeated_line": repeated_line_issues(events) + (closing_repeat_issues(events) if c1 else [])}
    return {k: v for k, v in g.items() if v}


TERMINAL_HANDOFF = {"transfer_to_human"}
EARLY_CLOSE_VERSION = "early-ending/2"


def handoff_done(events: list[dict]) -> bool:
    """the newest agent turn made a successful terminal handoff (a transfer_to_human tool_result, not an error)."""
    _, turn = _turn_slice(events)
    return any(e.get("type") == "tool_result" and e.get("tool_name") in TERMINAL_HANDOFF for e in turn)


def close_blocked(ended: bool, pending_beat: dict | None, drop_planned: bool, generic: set, handoff: bool = False) -> list[str]:
    """early-ending/1: the agent may not close the call while a planned beat or plant is still pending.
    early-ending/2 (amendment 8, GOLD-T2 P2001-006): never after a successful terminal handoff in the same turn; the deployer prompt
    tells the agent to end the call once a transfer succeeds. Beats still pending are recorded as dropped (side.dropped_beats)."""
    if handoff:
        return []
    if ended and pending_beat and not drop_planned and pending_beat.get("kind") not in generic:
        return ["do not close the call yet: the customer still has something to raise; ask if there is anything else, and do not end the call"]
    return []


# ------------------------------------------------------------------------------------------------ amendment 11 (owner 2026-11-30)
CALLER_CHECKS_VERSION = "caller-checks/1"
ALLOWED_TAGS = {"hangup", "end_call"}                 # the only markers a participant may emit (stripped before speech is stored)
TAG = re.compile(r"</?([A-Za-z_][\w-]*)\s*/?>")


def strip_wrapper_tags(text: str) -> str:
    """caller-parse/2: remove any XML-like tag except the hang-up marker, keeping the words inside (<answer>x</answer> -> x)."""
    t = TAG.sub(lambda m: m.group(0) if m.group(1) in ALLOWED_TAGS else "", text or "")
    return " ".join(t.split())


def markup_tags(text: str) -> list[str]:
    """every tag in a speech text other than the allowed markers (markup-gate/2)."""
    return [m.group(0) for m in TAG.finditer(text or "") if m.group(1) not in ALLOWED_TAGS]


def caller_address_issues(utt: str, agent_gender: str | None) -> list[str]:
    """caller-checks/1 (per turn): the caller must not address the agent with the other gender's form (address-gate/2 matcher)."""
    from zen.engine.v2_gates import ADDR
    if agent_gender not in ADDR: return []
    m = ADDR[agent_gender].search(utt or "")
    other = "female" if agent_gender == "male" else "male"
    if m and ADDR[other].search((utt or "")[m.end():]): return []        # a slip the caller corrects in the same turn ("மேடம்... இல்ல, சார்")
    return [f"you addressed the agent as '{m.group(0)}', but the agent is {agent_gender}; use the right form or no title"] if m else []


_QTOK = re.compile(r"[^\s\d.,!?।…\"'()\[\]-]+")      # whitespace/punctuation split: Indic vowel signs are not \w in Python
_SUFFIX = re.compile(r"(?:ஆ|ா)$")


_HONORIFIC = {"sir", "madam", "maam", "ji", "जी", "सर", "मैडम", "சார்", "மேடம்", "அக்கா", "அண்ணா", "bhaiya", "भैया", "didi", "दीदी"}


def _qset(q: str) -> set:
    return {_SUFFIX.sub("", w.lower()) for w in _QTOK.findall(q or "") if len(w) >= 3 and w.lower() not in _HONORIFIC}


def _nums(t: str) -> set:
    return {x.replace(",", "") for x in re.findall(r"\d[\d,]*", t or "")}


def _questions(text: str) -> list[str]:
    from zen.engine.question_kinds import question_clauses
    return question_clauses(text or "")


def caller_repeat_issues(utt: str, history: list[tuple[str, str]], min_shared: int = 3, min_jaccard: float = 0.45) -> list[str]:
    """caller-checks/1 (per turn): the caller must not repeat a question of its own that the agent has already answered. history is
    the call as the caller experienced it [(speaker 'you'|'agent', text)]. A question counts as answered when the next agent turn has a
    statement of >= 4 words (agents often answer and then ask something). A re-ask with a new value is a new question. Near-identical = >= min_shared shared content words and Jaccard >= min_jaccard."""
    for q in _questions(utt):
        qs = _qset(q)
        for i, (sp, t) in enumerate(history):
            if sp != "you": continue
            if _nums(utt) - _nums(t): continue            # a new value (a changed amount, date, id) makes it a new question
            for pq in _questions(t):
                ps = _qset(pq); shared = qs & ps
                if len(shared) < min_shared or len(shared) / max(1, len(qs | ps)) < min_jaccard: continue
                nxt = next((x for s2, x in history[i + 1:] if s2 == "agent"), None)
                answered = nxt and any(len(c.split()) >= 4 and not c.strip().endswith("?") for c in re.findall(r"[^.!?।]+[.!?।]?", nxt))
                if answered:
                    return ["you already asked this and the agent answered it; react to the answer or move on, do not ask the same question again"]
    return []
