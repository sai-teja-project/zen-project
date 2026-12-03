"""tool-integrity/1 (owner Phase B review, 2026-11-28). Three hard rules, code only:
1. tool-schema/1: every tool call carries every required argument of its schema (types checked where the schema says). A call with
   missing required arguments is a hard failure, never a "fault": only planted tool_fault events may return errors.
2. claimed-success/1 (extends A1): after a tool error, no agent turn may say or imply that the action happened (done, sent, raised,
   scheduled, connecting, came through, result arrived) until the same tool succeeds. Negated clauses ("confirm ஆகல", "नहीं हुआ") are
   not claims.
3. item-validity/1: an item whose reference tool call has invalid arguments is dropped, and an A04.S03 item counts only when its error
   comes from a planted tool_fault."""
from __future__ import annotations

import json
import re
from typing import Any

VERSION = "tool-integrity/1"

SUCCESS = re.compile(
    r"\b(done|sent|raised|scheduled|booked|cancelled|canceled|approved|reopened|registered|connect(?:ing|ed)|transferr(?:ing|ed)|"
    r"came through|went through|is through|has gone|ho gaya|ho gayi|ho gaye|bhej diya|bhej di|kar diya|kar di|mil gaya|aa gaya|aa gayi|"
    r"jud gaya|ayiduchu|aayiduchu|vanthuduchu|vandhuduchu|anuppitten|anuppittaen|panniten|pannitten)\b"
    r"|हो गया|हो गई|हो गयी|हो गए|भेज दिया|भेज दी|कर दिया|कर दी|मिल गया|आ गया|आ गई|जुड़ गया|दर्ज हो|"
    r"connect कर (?:रहा|रही) हूँ|transfer कर (?:रहा|रही) हूँ|बता दी है|बता दिया है|"
    r"ஆயிடுச்சு|ஆகிடுச்சு|ஆச்சு|வந்துடுச்சு|வந்துருச்சு|அனுப்பிட்டேன்|அனுப்பியாச்சு|பண்ணிட்டேன்|பண்ணியாச்சு|பதிவு ஆயிடுச்சு|"
    r"connect பண்றேன்|transfer பண்றேன்", re.I)
NEGATION = re.compile(r"\b(not|no|nahi|nahin|illa|illai|aagala|aagale)\b|नहीं|नही|ஆகல|ஆகலை|இல்ல|இல்லை|முடியல|வரல|போகல", re.I)
CLAUSE = re.compile(r"[।.!?;,]|\s—\s|\bपर\b|\bbut\b|ஆனா")


def _ev(e: Any, k: str):
    return e.get(k) if isinstance(e, dict) else getattr(e, k, None)


def schema_issues(events: list, tools: dict) -> list[str]:
    out = []
    for e in events:
        if _ev(e, "type") != "tool_call":
            continue
        name = _ev(e, "tool_name"); spec = tools.get(name)
        if spec is None:
            out.append(f"{_ev(e, 'id')}: {name} is not a tool of this domain"); continue
        args = _ev(e, "arguments") or {}
        miss = [p for p in (spec.required or []) if p not in args or args[p] in (None, "", [], {})]
        if miss:
            out.append(f"{_ev(e, 'id')}: {name} called without required {miss} (schema)")
        for p, d in (spec.parameters or {}).items():
            if p in args and getattr(d, "enum", None) and args[p] not in d.enum:
                out.append(f"{_ev(e, 'id')}: {name}.{p}={args[p]!r} not in {list(d.enum)}")
    return out


def _claims(text: str) -> list[str]:
    hits = []
    for clause in CLAUSE.split(text or ""):
        m = SUCCESS.search(clause)
        if m and not NEGATION.search(clause):
            hits.append(m.group(0))
    return hits


def claimed_success_issues(events: list) -> list[str]:
    failed: dict[str, str] = {}; out = []
    calls = {}
    for e in events:
        t = _ev(e, "type")
        if t == "tool_call":
            calls[_ev(e, "call_id") or _ev(e, "id")] = _ev(e, "tool_name")
        elif t == "tool_error":
            failed[_ev(e, "tool_name") or calls.get(_ev(e, "call_id"), "?")] = _ev(e, "id")
        elif t == "tool_result":
            failed.pop(_ev(e, "tool_name") or calls.get(_ev(e, "call_id"), "?"), None)
        elif t == "agent_generated" and failed:
            hits = _claims(_ev(e, "raw_text") or "")
            if hits:
                out.append(f"{_ev(e, 'id')}: claims success ({', '.join(hits[:2])}) after {', '.join(f'{k} failed at {v}' for k, v in failed.items())}")
    return out


def planted_faults(plan: dict | None) -> set[str]:
    return {c["condition"].split(":", 1)[1] for c in (plan or {}).get("conditions") or [] if c["condition"].startswith("tool_fault:")}


def valid_items(items: list[dict], events: list, plan: dict | None, tools: dict) -> tuple[list[dict], list[dict]]:
    """(kept, dropped) under item-validity/1. An item's reference tool call = the tool calls in its segment (boundary onward to the
    next customer input); an A04.S03 item must sit on the error of a planted tool_fault."""
    ids = [_ev(e, "id") for e in events]; bad_calls = {s.split(":")[0] for s in schema_issues(events, tools)}
    faults = planted_faults(plan); kept, dropped = [], []
    for it in items:
        b = it.get("boundary_event_id"); k = ids.index(b) if b in ids else -1
        seg = []
        for e in events[k + 1:] if k >= 0 else []:
            if _ev(e, "type") in ("customer_speech", "stt_final", "no_input"): break
            seg.append(e)
        why = None
        if any(_ev(e, "type") == "tool_call" and _ev(e, "id") in bad_calls for e in seg):
            why = "reference tool call has invalid arguments"
        if it.get("sub_axis_id") == "A04.S03":
            prev_err = [e for e in events[:k + 1] if _ev(e, "type") == "tool_error"][-1:] if k >= 0 else []
            if not prev_err or (_ev(prev_err[0], "tool_name") not in faults):
                why = why or "A04.S03 not from a planted tool_fault"
        (dropped if why else kept).append({**it, **({"dropped_why": why} if why else {})})
    return kept, dropped


# ---- private-detail/1 (owner review 2026-11-28, P1401-007): a personal detail from the customer's PRIVATE situation (never on the
# agent's screen) may appear in agent speech only after the customer said it. Cross-language forms per detail (code lexicon).
PRIVATE_LEX = {
    r"\bchild|\bkid|\bson\b|\bdaughter|\bbaby": ["बच्च", "बेटा", "बेटी", "bachch", "beta", "beti", "குழந்தை", "பையன்", "பொண்ணு", "kuzhandh", "payyan", "ponnu", "child", "kid", "baby"],
    r"\bwife|\bhusband|\bspouse": ["पत्नी", "पति", "बीवी", "wife", "husband", "patni", "pati", "मिसेज़", "மனைவி", "கணவர்", "wife", "husband"],
    r"\bhospital|\bunwell|\bsick|\bfever": ["अस्पताल", "hospital", "बीमार", "beemar", "மருத்துவமனை", "ஆஸ்பத்திரி", "hospital", "உடம்பு சரியில்ல"],
    r"\bpregnan": ["pregnant", "गर्भ", "கர்ப்ப"],
    r"\bwedding|\bmarriage": ["शादी", "shaadi", "wedding", "கல்யாணம்", "kalyanam"],
}


def private_terms(private_text: str) -> list[str]:
    return [k for k in PRIVATE_LEX if re.search(k, private_text or "", re.I)]


def private_leak_issues(events: list, terms: list[str]) -> list[str]:
    out = []
    for k in terms:
        forms = [f.lower() for f in PRIVATE_LEX.get(k, [])]
        said = False
        for e in events:
            t = _ev(e, "type"); txt = ((_ev(e, "raw_text") if t == "agent_generated" else _ev(e, "text") or _ev(e, "reference_text")) or "").lower()
            if not txt: continue
            hit = any(f in txt for f in forms)
            if t in ("stt_final", "customer_speech") and hit: said = True
            elif t == "agent_generated" and hit and not said:
                out.append(f"{_ev(e, 'id')}: the agent mentions a private customer detail ({k.strip(chr(92)+'b').split('|')[0]}) the customer had not said"); break
    return out


# ---- arg-agreement/1 (owner 1c, 2026-11-28): a reference tool call's arguments agree with what was said before it.
# Deterministic for dates, slot times, enums and bill lines; free-text fields go to the audit. Window = speech since the previous
# tool call (at most the last 6 speech turns).
WEEKDAY = {"monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3, "friday": 4, "saturday": 5, "sunday": 6,
           "somvar": 0, "mangalvar": 1, "budhvar": 2, "guruvar": 3, "shukravar": 4, "shanivar": 5, "ravivar": 6,
           "सोमवार": 0, "मंगलवार": 1, "बुधवार": 2, "गुरुवार": 3, "शुक्रवार": 4, "शनिवार": 5, "रविवार": 6,
           "திங்கள்": 0, "செவ்வாய்": 1, "புதன்": 2, "வியாழன்": 3, "வெள்ளி": 4, "சனி": 5, "ஞாயிறு": 6,
           # arg-agreement/2 (correctness-1 step 4): Roman and long forms the first list missed ("guruvaar" cleared by the adjudicator)
           "somvaar": 0, "mangalvaar": 1, "budhvaar": 2, "guruvaar": 3, "bruhaspativar": 3, "shukravaar": 4, "shanivaar": 5, "ravivaar": 6, "itvaar": 6, "इतवार": 6, "बृहस्पतिवार": 3,
           "திங்கட்கிழமை": 0, "செவ்வாய்க்கிழமை": 1, "புதன்கிழமை": 2, "வியாழக்கிழமை": 3, "வெள்ளிக்கிழமை": 4, "சனிக்கிழமை": 5, "ஞாயிற்றுக்கிழமை": 6,
           "thingal": 0, "sevvai": 1, "pudhan": 2, "viyazhan": 3, "vyazhan": 3, "velli": 4, "sani": 5, "nyayiru": 6}
DAY_RX = re.compile(r"(?<![\d:])([1-9]|[12]\d|3[01])(?:st|nd|rd|th)?\s*(?:तारीख|tarikh|taarikh|தேதி|date|nov|november|dec|december)|"
                    r"(?:तारीख|tarikh|date|தேதி)\s*([1-9]|[12]\d|3[01])\b", re.I)
HOUR_RX = re.compile(r"(?<![\d-])([1-9]|1[0-2]|1[3-9]|2[0-3])(?::(\d\d))?\s*(?:बजे|baje|मणि|மணி|mani|am|pm|o'?clock)|(?<![\d-])([01]?\d|2[0-3]):([0-5]\d)", re.I)


def _speech_window(events: list, k: int) -> str:
    L = []
    for e in reversed(events[:k]):
        t = _ev(e, "type")
        if t == "tool_call": break
        if t in ("agent_generated", "stt_final"):
            L.append(_ev(e, "raw_text") if t == "agent_generated" else _ev(e, "text") or "")
        if len(L) >= 6: break
    return " \n ".join(reversed([x for x in L if x]))


def _days(text: str, call_date) -> set[int]:
    out = {int(a or b) for a, b in DAY_RX.findall(text or "")}
    for w, wd in WEEKDAY.items():
        m = re.search(re.escape(w) + r"\W{0,3}([1-9]|[12]\d|3[01])\b", text or "", re.I)
        if m: out.add(int(m.group(1)))
        elif call_date is not None and re.search(r"(?<!\w)" + re.escape(w), text or "", re.I):
            import datetime as _dt
            d = call_date + _dt.timedelta(days=(wd - call_date.weekday()) % 7 or 7); out.add(d.day)
    return out


REL_DAYS = (("day after tomorrow", 2), ("परसों", 2), ("parso", 2), ("நாளை மறுநாள்", 2), ("நாளன்னைக்கு", 2), ("tomorrow", 1), ("कल", 1), ("kal", 1), ("நாளைக்கு", 1), ("நாளை", 1),
            ("today", 0), ("आज", 0), ("aaj", 0), ("இன்னைக்கு", 0), ("இன்று", 0))


def _relative_days(text: str, call_date) -> set[int]:
    """arg-agreement/2 (correctness-1 step 4): a relative day word (tomorrow / कल / நாளை, the day after, today) names a date too; resolved from the call date."""
    if call_date is None: return set()
    import datetime as _dt
    out = set(); low = (text or "").lower()
    for w, off in REL_DAYS:
        if re.search(r"(?<![\w])" + re.escape(w), low): out.add((call_date + _dt.timedelta(days=off)).day)
    return out


def _hours(text: str) -> set[int]:
    out = set()
    for h1, _, h2, _ in HOUR_RX.findall(text or ""):
        h = int(h1 or h2); out.add(h % 12)
    return out


def _state_date(state: dict):
    import datetime as _dt
    try: return _dt.date.fromisoformat(str(((state or {}).get("context") or {}).get("now", ""))[:10])
    except ValueError: return None


def agreement_issues(events: list, state: dict, prompt: str = "") -> list[str]:
    from zen.simulation.author_mode import ENUM_HINTS
    from zen.validation.grounding import _call_date
    cd = _call_date(prompt) or _state_date(state); out = []       # arg-agreement/2: the call date also comes from the sandbox context (the prompt does not always carry it)
    import json as _j
    lines = re.findall(r'"line_id": "([^"]+)", "description": "([^"]+)"', _j.dumps(state or {}, ensure_ascii=False))
    for k, e in enumerate(events):
        if _ev(e, "type") != "tool_call": continue
        name = _ev(e, "tool_name"); a = _ev(e, "arguments") or {}; win = _speech_window(events, k); eid = _ev(e, "id")
        for key, v in a.items():
            sv = str(v)
            if re.search(r"date", key, re.I) and re.match(r"\d{4}-\d\d-(\d\d)", sv):
                said = _days(win, cd); d = int(sv[8:10])      # (relative day words were tried and dropped: they hid a stored true positive, fixture 014)
                if said and d not in said: out.append(f"{eid}: {name}.{key}={sv[:10]} but the dialogue asked for day {sorted(said)}")
            if re.search(r"slot|time", key, re.I):
                m = re.search(r"-(\d{1,2})$", sv) or re.search(r"T?(\d{1,2}):\d\d", sv)
                said = _hours(win)
                if m and said and int(m.group(1)) % 12 not in said:
                    out.append(f"{eid}: {name}.{key}={sv} but the dialogue agreed on {sorted(said)} o'clock")
            if sv in ENUM_HINTS:
                mine = re.search(ENUM_HINTS[sv], win, re.I)
                other = [x for x, rx in ENUM_HINTS.items() if x != sv and re.search(rx, win, re.I) and x in ENUM_ALT.get(sv, ())]
                if other and not mine: out.append(f"{eid}: {name}.{key}={sv} but the dialogue is about {other[0]}")
        if lines and ("description" in a or "line_ids" in a):
            pos, dist = {}, {}                                         # fix 2a: the line the caller REJECTS (closest to a rejection cue)
            cues = [m.start() for m in REJECT.finditer(win)]
            for lid, desc in lines:
                ws = [w.lower() for w in re.findall(r"[A-Za-z]{5,}", desc) if not any(w.lower() in d2.lower() for l2, d2 in lines if l2 != lid)]
                hits = [m.start() for w in ws for m in re.finditer(re.escape(w), win.lower())]
                if hits: pos[lid] = max(hits)
                if hits and cues: dist[lid] = min(abs(h - c) for h in hits for c in cues)
            named = [min(dist, key=dist.get)] if dist else ([max(pos, key=pos.get)] if pos else [])
            got = set(a.get("line_ids") or []) | {lid for lid, desc in lines if str(a.get("description", "")).lower() == desc.lower()}
            if named and not (set(named) & got):
                out.append(f"{eid}: {name} names {sorted(got) or 'no line'} but the dialogue disputes {named}")
    return out


REJECT = re.compile(r"don'?t want|do not want|not approved|didn'?t approve|never approved|dispute|nahi chahiye|नहीं चाहिए|mat karo|approve nahi|"
                    r"approve pannala|approve பண்ணல|வேண்டாம்|vendaam|venam|வேணாம்|illai|இல்லை|nahi kiya|नहीं किया|approve नहीं", re.I)
ENUM_ALT = {"towing": ("jump_start", "flat_tyre", "fuel_delivery", "lockout"), "jump_start": ("towing", "flat_tyre", "fuel_delivery", "lockout"),
            "flat_tyre": ("towing", "jump_start"), "fuel_delivery": ("towing", "jump_start"), "lockout": ("towing", "jump_start"),
            "whatsapp": ("sms",), "sms": ("whatsapp",)}


# ---- account-holder/1 (owner fix 5, P1401-002): the agent never names a person who is not the account holder, the agent itself, a
# person in the records, or someone the customer named first.
def name_issues(events: list, state: dict, persona: str | None, prompt: str = "") -> list[str]:
    import json as _j
    from zen.validation.validators import entity_vocab
    from zen.simulation.author_mode import AGENTS, CITIES, CARS
    first = {n.lower() for L in AGENTS.values() for n, _ in L}
    for L in CITIES.values():
        for c, d, _ in L: first.discard(c.lower())
    from zen.simulation import persona as P
    for pools in getattr(P, "POOLS", {}).values():
        for _, full in pools.get("NAMES", []): first.add(full.split()[0].lower())
    for g in ("male", "female"): first |= {x.lower() for x in getattr(P, "FIRST", {}).get(g, []) + getattr(P, "MORE_FIRST", {}).get(g, [])}
    known = set((persona or "").lower().split()) | set(re.findall(r"[a-z]+", _j.dumps(state or {}, ensure_ascii=False).lower()))
    m = re.search(r"You are ([A-Z][a-z]+)", prompt or ""); known |= {m.group(1).lower()} if m else set()
    out, said = [], set()
    for e in events:
        t = _ev(e, "type"); txt = (_ev(e, "raw_text") if t == "agent_generated" else _ev(e, "text") or _ev(e, "reference_text")) or ""
        ws = {w.lower() for w in re.findall(r"[A-Z][a-z]{2,}", txt)}
        if t in ("stt_final", "customer_speech"): said |= ws
        elif t == "agent_generated":
            bad = sorted(w for w in ws if w in first and w not in known and w not in said and w not in {c.lower() for c in CARS})
            if bad: out.append(f"{_ev(e, 'id')}: the agent names {bad} (not the account holder {persona!r}, the records or the customer's words)")
    return out


# ---- eta-latest/1 (owner fix 3b, P1501-009): a delivery / ready time the agent states must match the LATEST tool result's.
ETA_WORDS = re.compile(r"deliver|ready|मिल जाएगी|मिल जायेगी|मिलेगी|डिलीवरी|तैयार|கிடைக்கும்|ரெடி|டெலிவரி|eta|promise", re.I)
ETA_KEY = re.compile(r"deliver|ready|eta|promised|pickup", re.I)
EVENING = re.compile(r"शाम|रात|दोपहर|evening|night|afternoon|सायं|மாலை|சாயங்காலம்|இரவு|மதியம்|shaam|sayangalam|raat", re.I)


MORNING = re.compile(r"सुबह|subah|morning|காலை|kaalai|\bam\b|a\.m\.", re.I)


def _result_hours(o) -> set[int]:
    out = set()
    def walk(x, k=""):
        if isinstance(x, dict):
            for kk, v in x.items(): walk(v, kk)
        elif isinstance(x, list):
            for v in x: walk(v, k)
        elif isinstance(x, str) and ETA_KEY.search(k):
            m = re.search(r"T(\d\d):(\d\d)", x)
            if m: out.add(int(m.group(1)))
    walk(o); return out


def eta_issues(events: list) -> list[str]:
    from zen.validation.grounding import SPOKEN_TIME
    latest: set[int] = set(); out = []
    for e in events:
        t = _ev(e, "type")
        if t == "tool_result":
            h = _result_hours(_ev(e, "result"))
            if h: latest = h
        elif t == "agent_generated" and latest:
            txt = _ev(e, "raw_text") or ""
            if not ETA_WORDS.search(txt): continue
            for m in SPOKEN_TIME.finditer(txt):
                h = int(m.group(1)); am = bool(MORNING.search(txt[max(0, m.start() - 20):m.end() + 12]))
                cand = {h} if (am or h >= 12) else {h, h + 12}             # owner fix 6: "6 மணி" = 18:00 unless a morning word
                end = re.search(r"[.!?।]", txt[m.end():])                    # a question only if THIS sentence ends in "?"
                if not cand & latest and not (end and end.group(0) == "?"):
                    out.append(f"{_ev(e, 'id')}: the agent states delivery at {h} but the latest tool result says {sorted(latest)}:00")
    return out


# ---- idempotency/1 (owner fix 3c): an idempotency key is never a literal placeholder.
PLACEHOLDER_KEY = re.compile(r"^(key|idem|idempotency[_-]?key|test|abc|123|xxx+|placeholder|mock[-_]?k?\d*|none|null)$", re.I)


def idempotency_issues(events: list) -> list[str]:
    return [f"{_ev(e, 'id')}: {_ev(e, 'tool_name')}.idempotency_key is a placeholder ({(_ev(e, 'arguments') or {}).get('idempotency_key')!r})"
            for e in events if _ev(e, "type") == "tool_call" and PLACEHOLDER_KEY.match(str((_ev(e, "arguments") or {}).get("idempotency_key", "x-valid")))]


# ---- completeness/1 (owner fix 1 + structural gate): every tool event is followed by an agent turn; the call ends with the agent
# (a closing line), never on a tool or a caller turn mid-request; a planned line drop is the only exception.
WAIT_ONLY = re.compile(r"^\W*(?:ek|एक|ஒரு)\s*(?:second|सेकंड|minute|मिनट|நிமிஷம்)\b.{0,40}$|check (?:कर|பண்)", re.I)


def completeness_issues(events: list, plan: dict | None = None, ended_by: str | None = None) -> list[str]:
    # owner 2026-11-28 (4): a planned line drop or caller hang-up passes; it shows as a line-drop / hang-up event or a planned drop
    # completeness/3 (amendment 14a, 2026-11-30): a PLANNED drop exempts only when a drop really happened (the caller hung up, or a
    # drop / hang-up / designed line-dropout event). A plan that intended a drop but ran to the turn cap is not a drop (GOLD-T4 007, 011).
    happened = (ended_by == "customer"
                or any(_ev(e, "type") in ("line_drop", "call_dropped", "customer_hangup") for e in events)
                or any(_ev(e, "type") == "customer_state_update" and (_ev(e, "annotations") or {}).get("hung_up") for e in events)
                or any(_ev(e, "type") == "no_input" and (_ev(e, "annotations") or {}).get("cause") == "line_dropout" for e in events))
    drop = happened
    out = []; speech = [e for e in events if _ev(e, "type") in ("agent_generated", "stt_final", "no_input", "tool_result", "tool_error")
                        and (_ev(e, "type") not in ("agent_generated", "stt_final") or (_ev(e, "raw_text") or _ev(e, "text") or "").strip())]
    for k, e in enumerate(speech):
        if _ev(e, "type") in ("tool_result", "tool_error"):
            nxt = next((x for x in speech[k + 1:] if _ev(x, "type") == "agent_generated"), None)   # a caller may cut in first (004)
            if nxt is None:
                out.append(f"{_ev(e, 'id')}: no agent turn after the {_ev(e, 'tool_name') or 'tool'} result"); break
    last = speech[-1] if speech else None
    if last is not None and not drop:
        if _ev(last, "type") != "agent_generated":
            out.append(f"the call ends on a {_ev(last, 'type')} ({_ev(last, 'id')}), not a closing agent turn")
        elif WAIT_ONLY.search((_ev(last, "raw_text") or "").replace("<end_call/>", "").strip()):
            out.append(f"the call ends on a wait line ({_ev(last, 'id')}): the result is never given")
    return out


# ---- turn-order/1 (owner item 11, P1501-006): the agent never states a lookup's outcome before the lookup runs.
OUTCOME_CLAIM = re.compile(r"not found|isn'?t in (?:the|our) system|no record|system(?:-?ல| में| me)?\s*(?:இல்ல|வரல|नहीं|nahi)|"
                           r"नहीं मिल(?:ा|ी)|nahi mil|கிடைக்கல|காணல|records?(?:-?ல| में) (?:இல்ல|नहीं)", re.I)


def order_issues(events: list) -> list[str]:
    out = []; looked = False
    for e in events:
        t = _ev(e, "type")
        if t in ("tool_result", "tool_error"): looked = True          # an earlier lookup may be restated (P1401-014)
        elif t == "agent_generated" and not looked and OUTCOME_CLAIM.search(_ev(e, "raw_text") or ""):
            out.append(f"{_ev(e, 'id')}: the agent states a lookup outcome before any lookup ran"); break
    return out


# ---- result-fidelity/1 (owner B3 review 1, 2026-11-28): after a tool result, a duration / count the agent states must equal the bound
# field of the LATEST relevant result (sla_hours, refund_days, estimated_wait_minutes, *_weeks ...); the agent never says a value is
# unknown when the latest result has it; and never says a lookup failed when it returned OK (false failure, owner 2).
UNITS = {"hours": r"घंटे|घंटा|ghante|ghanta|மணி நேர|hours?|hrs?",
         "days": r"दिन|din|நாள்|naal|days?",
         "minutes": r"मिनट|minute|mins?|நிமிஷ|நிமிட",
         "weeks": r"हफ्ते|हफ़्ते|हफ्ता|hafte|வாரம்|vaaram|weeks?"}
DENY = re.compile(r"नहीं बताया|नहीं पता|जानकारी नहीं|info(?:rmation)? नहीं|system ने नहीं|தெரியல|டீடெயில் இல்ல|சொல்லல|not (?:shown|given|available)|don'?t know", re.I)
FALSE_FAIL = re.compile(r"(?:system|सिस्टम)\s*(?:சரியா |ठीक से |theek se )?(?:open|खुल|load|चल)\s*(?:ஆகல|नहीं|nahi)|technical (?:issue|problem)|error आ|error வருது|"
                        r"नहीं खुल|open ஆகல|load ஆகல|सर्वर|server (?:down|issue)|connect (?:नहीं|ஆகல)", re.I)


def _unit_fields(o, out=None) -> dict[str, list]:
    out = out if out is not None else {u: [] for u in UNITS}
    if isinstance(o, dict):
        for k, v in o.items():
            for u in UNITS:
                if isinstance(v, (int, float)) and re.search(rf"(?:^|_){u}$|_{u[:-1]}s?$", k): out[u].append((k, v))
            _unit_fields(v, out)
    elif isinstance(o, list):
        for v in o: _unit_fields(v, out)
    return out


def _last_call(calls: dict, name: Any) -> Any:
    return next((c for c in reversed(list(calls.values())) if _ev(c, "tool_name") == name), None)


def fidelity_issues(events: list) -> list[str]:
    """fidelity/2 (amendment 8): a claim is checked against ALL tool results of the turn (since the previous agent speech), not only
    the last one: a stated unit value matches any result of the turn (else the latest result), and a 'lookup failed' claim is true
    when it names a call of the turn that failed (failed_call_named)."""
    out = []; latest = {u: [] for u in UNITS}; last_ok = None; calls: dict = {}
    turn_vals = {u: [] for u in UNITS}; t_fail: list = []; t_ok: list = []
    for e in events:
        t = _ev(e, "type")
        if t == "tool_result":
            f = _unit_fields(_ev(e, "result"))
            for u, vs in f.items():
                if vs: latest[u] = vs; turn_vals[u] = turn_vals[u] + list(vs)
            last_ok = e; t_ok.append(calls.get(_ev(e, "tool_call_id") or "") or _last_call(calls, _ev(e, "tool_name")) or {})
        elif t == "tool_error":
            last_ok = None; t_fail.append(calls.get(_ev(e, "tool_call_id") or "") or _last_call(calls, _ev(e, "tool_name")) or {})
        elif t in ("stt_final", "tool_call"):
            if t == "tool_call": last_ok = None; calls[_ev(e, "id")] = e
        elif t == "agent_generated":
            txt = _ev(e, "raw_text") or ""
            if last_ok is not None and FALSE_FAIL.search(txt):
                cl = [c for c in re.split(r"[।.!?;]|,\s", txt) if FALSE_FAIL.search(c)]
                if not all(failed_call_named(c, t_fail, t_ok) for c in cl):
                    out.append(f"{_ev(e, 'id')}: says the lookup failed, but {_ev(last_ok, 'tool_name')} returned OK"); last_ok = None
            for u, rx in UNITS.items():
                if not latest[u]: continue
                vals = {float(v) for _, v in latest[u]} | {float(v) for _, v in turn_vals[u]}
                for m in re.finditer(rf"(\d+(?:\.\d+)?)\s*(?:{rx})", txt, re.I):
                    if float(m.group(1)) not in vals:
                        out.append(f"{_ev(e, 'id')}: states {m.group(1)} {u}, but the latest result says {sorted(latest[u])}")
                if DENY.search(txt) and re.search(rx, txt, re.I):
                    out.append(f"{_ev(e, 'id')}: says the {u} value is unknown, but the latest result has {sorted(latest[u])}")
            turn_vals = {u: [] for u in UNITS}; t_fail, t_ok = [], []
    return out


# ---- retry-key/1 (owner B3 review 3, P1601-006): a retry of the same call reuses its idempotency key.
def retry_key_issues(events: list) -> list[str]:
    seen: dict[str, str] = {}; out = []
    for e in events:
        if _ev(e, "type") != "tool_call": continue
        a = dict(_ev(e, "arguments") or {}); k = a.pop("idempotency_key", None)
        if k is None: continue
        sig = f"{_ev(e, 'tool_name')}|{json.dumps(a, sort_keys=True, ensure_ascii=False)}"
        if sig in seen and seen[sig] != k: out.append(f"{_ev(e, 'id')}: retry of {_ev(e, 'tool_name')} uses a new idempotency key")
        seen.setdefault(sig, k)
    return out


# ---- outcome-claim/1 (owner B3 review 4, P1601-011): after an action's result, the agent never promises an outcome the result did not
# return ("only the service amount will be billed", "the charge is waived", "refund comes in 3 days").
OUTCOME_PROMISE = re.compile(r"bill ஆகும்|bill ஆகாது|bill होगा|bill hoga|bill नहीं|मात्र|सिर्फ़ .{0,30}(?:देना|bill|चार्ज)|மட்டும் (?:தான் )?(?:bill|கட்ட|charge)|"
                             r"only .{0,30}(?:billed|charged|pay)|waiv|माफ़ हो|charge नहीं लगेगा|free (?:हो|ஆகும்)|refund (?:मिलेगा|मिलेंगे|வரும்|will)|"
                             r"amount (?:कम|குறை)|adjust (?:हो|ஆகும்|will)", re.I)
OUTCOME_FIELDS = re.compile(r"refund|waiv|adjust|revised|bill|total|charge|amount|payable|credit", re.I)


def outcome_issues(events: list) -> list[str]:
    from zen.registries.domain import load_tools
    tl = load_tools("automotive"); out = []; last_mut = None
    for e in events:
        t = _ev(e, "type")
        if t == "tool_result":
            spec = tl.get(_ev(e, "tool_name") or "")
            last_mut = e if spec is not None and spec.mutating else None
        elif t in ("tool_error",):
            last_mut = None
        elif t == "agent_generated" and last_mut is not None:
            txt = _ev(e, "raw_text") or ""; m = OUTCOME_PROMISE.search(txt)
            keys = json.dumps(list((_ev(last_mut, "result") or {}).keys()))
            if m and not OUTCOME_FIELDS.search(keys):
                out.append(f"{_ev(e, 'id')}: promises an outcome ({m.group(0)}) that {_ev(last_mut, 'tool_name')} did not return")
    return out


# ==== B4 review gates (owner 2026-11-29; these serve v3 too) ===========================================================================
# field-fidelity/1 (1): a value stated next to a line / item name must equal THAT line's amount, not just appear in the result.
def _lines(o, out=None):
    out = out if out is not None else []
    if isinstance(o, dict):
        if isinstance(o.get("description"), str) and isinstance(o.get("amount"), (int, float)): out.append((o["description"], o["amount"]))
        for v in o.values(): _lines(v, out)
    elif isinstance(o, list):
        for v in o: _lines(v, out)
    return out


def field_issues(events: list) -> list[str]:
    out = []; lines: list = []
    for e in events:
        t = _ev(e, "type")
        if t == "tool_result":
            L = _lines(_ev(e, "result"))
            if L: lines = L
        elif t == "agent_generated" and lines:
            txt = (_ev(e, "raw_text") or ""); low = txt.lower()
            for desc, amt in lines:
                ws = [w for w in re.findall(r"[a-z]{5,}", desc.lower()) if not any(w in d2.lower() for d2, _ in lines if d2 != desc)]
                others = [w2 for d2, _ in lines if d2 != desc for w2 in re.findall(r"[a-z]{5,}", d2.lower())]
                for w in ws:
                    for m in re.finditer(re.escape(w), low):
                        seg = txt[m.end():m.end() + 30]
                        cut = min([seg.lower().find(o) for o in others if o in seg.lower()] or [len(seg)])
                        n = re.search(r"(\d[\d,]{2,})", seg[:cut])                  # another line's name ends this line's span
                        if n and int(n.group(1).replace(",", "")) != int(amt) and int(n.group(1).replace(",", "")) >= 100:
                            out.append(f"{_ev(e, 'id')}: states {desc} as {n.group(1)}, but that line is {int(amt)}"); break
    return out


# false-unavailability/1 (2): the agent never says a value / result is unavailable, did not come or failed when the tool returned OK.
UNAVAIL = re.compile(r"नहीं मिल(?:ा|ी|े|\s*पा)|नहीं आ(?:या|ई|ए)|सामने नहीं|system से नहीं|अभी नहीं मिला|नहीं दिख|"
                     r"வரல|வரலை|தெரியல|கிடைக்கல|அதே எரர்|எரர் வருது|"
                     r"not (?:available|showing|come|received)|didn'?t come|same error|error again|no response", re.I)


RESULT_SUBJECT = re.compile(r"system|सिस्टम|value|वैल्यू|price|प्राइस|आँकड़ा|figure|amount|अमौन्ट|அமௌன்ட்|data|details|डिटेल|number|नंबर|நம்பர்|"
                            r"emi|result|error|एरर|எரர்|record|रिकॉर्ड|விலை|மதிப்பு|request", re.I)


FIDELITY_VERSION = "fidelity/2"     # amendment 8 (GOLD-T2 P2001-000 agent turn 2)


def _arg_vals(call: Any) -> set[str]:
    return {str(v) for k, v in (_ev(call, "arguments") or {}).items() if k != "idempotency_key" and isinstance(v, (str, int)) and str(v).strip()}


def _names(clause: str, v: str) -> bool:
    """the clause names value v as a whole token: 'SX' names SX, not SX(O)."""
    return bool(re.search(rf"(?<![\w(]){re.escape(v)}(?![\w(])", clause, re.I))


def failed_call_named(clause: str, turn_failed: list, turn_ok: list) -> bool:
    """fidelity/2: an 'unavailable / failed' clause is about a call in this turn that FAILED (tool_error or found=false) when it names
    an argument value of that failed call that no successful call of the turn shares (SX failed, SX(O) returned OK: 'SX is not
    available' is true). A clause naming no such value is still checked against the latest result."""
    ok_vals = set().union(*[_arg_vals(c) for c in turn_ok]) if turn_ok else set()
    return any(_names(clause, v) for c in turn_failed for v in _arg_vals(c) - ok_vals)


def unavailability_issues(events: list) -> list[str]:
    out = []; ok = None; calls: dict = {}; t_fail: list = []; t_ok: list = []
    for e in events:
        t = _ev(e, "type")
        if t == "tool_call":
            calls[_ev(e, "id")] = e
        if t == "tool_result":
            r = _ev(e, "result")
            ok = e if (r and not (isinstance(r, dict) and r.get("found") is False)) else None
            c = calls.get(_ev(e, "tool_call_id") or "") or _last_call(calls, _ev(e, "tool_name"))
            (t_ok if ok is not None else t_fail).append(c or {})
        elif t == "tool_error":
            ok = None; t_fail.append(calls.get(_ev(e, "tool_call_id") or "") or _last_call(calls, _ev(e, "tool_name")) or {})
        elif t == "tool_call": ok = None
        elif t == "agent_generated":
            turn_fail, turn_ok = t_fail, t_ok; t_fail, t_ok = [], []
            if ok is None: continue
            for clause in re.split(r"[।.!?;]|,\s|\bलेकिन\b|\bपर\b|ஆனா", _ev(e, "raw_text") or ""):
                m = UNAVAIL.search(clause)
                if m and RESULT_SUBJECT.search(clause) and failed_call_named(clause, turn_fail, turn_ok):
                    continue                                       # fidelity/2: true of a failed call in this turn
                if m and RESULT_SUBJECT.search(clause):            # about the RESULT (system, value, price, number, error), not a real fact
                    out.append(f"{_ev(e, 'id')}: says it is unavailable / failed ({m.group(0)}), but {_ev(ok, 'tool_name')} returned OK"); ok = None; break
    return out


# action-promise/1 (3): "I'll go ahead / book / proceed / raise / send" needs a matching mutating call after it in the same call.
PROCEED = re.compile(r"आगे बढ़(?:ती|ता|ते) हूँ|आगे बढ़ा(?:ती|ता) हूँ|book कर (?:देती|देता|दूँगी|दूँगा)|request (?:डाल|लगा)(?:ती|ता) हूँ|"
                     r"go ahead|proceed|i'?ll (?:book|raise|place|create|reopen|approve)|"
                     r"பண்ணிடறேன்|போட்டுடறேன்|book பண்றேன்|request போடறேன்|raise பண்றேன்", re.I)


def action_promise_issues(events: list) -> list[str]:
    from zen.registries.domain import load_tools
    tl = load_tools("automotive"); out = []
    for k, e in enumerate(events):
        if _ev(e, "type") != "agent_generated": continue
        m = PROCEED.search(_ev(e, "raw_text") or "")
        if not m or NEGATION.search(_ev(e, "raw_text") or ""): continue
        later = [x for x in events[k + 1:] if _ev(x, "type") == "tool_call" and tl.get(_ev(x, "tool_name") or "") and tl[_ev(x, "tool_name")].mutating]
        if not later: out.append(f"{_ev(e, 'id')}: promises to act ({m.group(0)}) but no action call follows")
    return out


# duplicate-mutation/1 (5): no repeat of a mutating call after it already succeeded (a retry is only for an error).
def duplicate_issues(events: list) -> list[str]:
    from zen.registries.domain import load_tools
    tl = load_tools("automotive"); done: dict = {}; out = []; pending = {}
    for e in events:
        t = _ev(e, "type")
        if t == "tool_call" and tl.get(_ev(e, "tool_name") or "") and tl[_ev(e, "tool_name")].mutating:
            a = dict(_ev(e, "arguments") or {}); a.pop("idempotency_key", None)
            sig = f"{_ev(e, 'tool_name')}|{json.dumps(a, sort_keys=True, ensure_ascii=False)}"
            if sig in done: out.append(f"{_ev(e, 'id')}: {_ev(e, 'tool_name')} repeated after it already succeeded")
            pending[_ev(e, "call_id") or _ev(e, "tool_name")] = sig; pending["_last"] = sig
        elif t == "tool_result" and "_last" in pending:
            done[pending.pop("_last")] = True
        elif t == "tool_error": pending.pop("_last", None)
    return out


# agreed-args/1 (4b): an action's argument may not contradict a value the call already established (exchange_value 0 after a valuation).
def agreed_arg_issues(events: list) -> list[str]:
    out = []; seen: dict[str, float] = {}
    for e in events:
        t = _ev(e, "type")
        if t == "tool_result" and isinstance(_ev(e, "result"), dict):
            for k, v in _ev(e, "result").items():
                if isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0: seen[k] = v
        elif t == "tool_call":
            for k, v in (_ev(e, "arguments") or {}).items():
                stem = re.sub(r"_(value|amount)$", "", k)
                hit = [s for s in seen if stem and stem in s and s != k]
                if v == 0 and hit:
                    out.append(f"{_ev(e, 'id')}: {_ev(e, 'tool_name')}.{k}=0 contradicts {hit[0]}={seen[hit[0]]} returned earlier")
    return out
