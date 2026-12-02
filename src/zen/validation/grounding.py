"""Prospective grounding of reference-agent claims (added 2026-11-17, Priority 0).

Root cause addressed: the whole-call author sees the full initial world state, so a reference agent can state
facts (available days, slots, IDs) that are true in the world but were never visible to the agent at that point.
The existing checks covered only numbers >= 1000 and entity tokens from hidden speech. These checks reconstruct the
agent-visible context *prospectively* (only events before the decision) and require:

1. weekday grounding — every weekday the agent names must be (a) mentioned earlier in visible input or the agent's own
   earlier speech, or (b) the weekday of a date that is visible (system prompt incl. current date, tool arguments
   it sent, tool results it received);
2. identifier grounding — every ID-like string argument of a tool call (slot, appointment, job card, item, line,
   booking, complaint...) must already be visible; idempotency keys are exempt (authored by the agent).

Both are deterministic and language-aware through the weekday names in the language registry. They do not detect
semantic claims without dates or IDs (e.g. unsupported technical advice) — see audit prompt v2 for those.
"""
from __future__ import annotations

import datetime as dt
import json
import re
from typing import Any

from zen.registries.languages import load_language
from zen.schemas.trace import Trace

ID_RE = re.compile(r"\b[A-Z]{1,5}-\d{2,}(?:-\d+)?\b")
SPOKEN_ID_RE = re.compile(r"\b[A-Z]{1,5}[\s-]?\d{2,}(?:[\s-]\d+)?\b")  # 'BK 2301' as transcribed


def _ids(text: str) -> set[str]:
    """Visible identifiers, normalised so that spoken 'BK 2301' grounds 'BK-2301'."""
    out = {re.sub(r"[\s-]", "", m) for m in SPOKEN_ID_RE.findall(text or "")}
    # fragmented-ids/1 (owner B3 review 5, P1601-006): an id said in pieces ("CMP... ... 8290") is the heard id CMP-8290
    out |= {a + b for a, b in re.findall(r"\b([A-Z]{2,5})(?:[\s.\-…,]|dash)*?(\d{3,})\b", text or "")}
    # 2026-11-22: identifier spoken/transcribed as letters + number words ('BK do hazaar teen sau ek' -> BK2301)
    from zen.validation.spoken_numbers import spoken_values
    for m in re.finditer(r"\b([A-Z]{1,5})[\s-]+((?:\S+\s*){1,8})", text or ""):
        vals = spoken_values(m.group(2))
        if vals and vals[0][0] >= 10 and not re.match(r"\d", m.group(2)):
            out.add(m.group(1) + str(vals[0][0]))
    return out


DATE_RE = re.compile(r"\b(20\d\d)-(\d\d)-(\d\d)(?=T|\b)")  # also inside ISO datetimes
EN = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
VISIBLE_INPUT = ("stt_final", "tool_result", "tool_error", "tool_pending", "tts_interrupted", "no_input")


def weekday_lexicon(language: str) -> dict[str, int]:
    names = load_language(language).weekday_names
    native = names[: names.index("Monday")] if "Monday" in names else names
    if len(native) == 8:  # one alias for Thursday (गुरुवार/बृहस्पतिवार, வியாழன்/வியாழக்கிழமை, വ്യാഴം/വ്യാഴാഴ്ച)
        idx = [0, 1, 2, 3, 3, 4, 5, 6]
    elif len(native) == 7:
        idx = list(range(7))
    else:
        raise ValueError(f"{language}: cannot map {len(native)} native weekday names")
    lex = {n: i for n, i in zip(native, idx)}
    lex.update({n: i for i, n in enumerate(EN)})
    import os
    if language == "hi-IN" and os.environ.get("ZEN_VALIDATOR_FIX", "0") == "1":      # recogniser spellings in the received (romanised) text
        lex.update(dict(zip("somvar somwar mangalvar mangalwar budhvar budhwar guruvar guruwar shukravar shukrawar shukrwar shanivar shaniwar ravivar raviwar itvar itwar".split(),
                            [0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 4, 5, 5, 6, 6, 6, 6])))
    return lex


def weekdays_in(text: str, lex: dict[str, int]) -> set[int]:
    found = set()
    for name, i in sorted(lex.items(), key=lambda x: -len(x[0])):
        if re.search(r"[A-Za-z]", name):
            if re.search(rf"\b{name}\b", text, re.I):
                found.add(i)
        elif name in text:
            found.add(i)
    return found


def _dates(text: str) -> set[int]:
    out = set()
    for y, m, d in DATE_RE.findall(text):
        try:
            out.add(dt.date(int(y), int(m), int(d)).weekday())
        except ValueError:
            pass
    return out


# Day-of-month mentions ("19ನೇ ತಾರೀಖು", "19th", "19 तारीख", "19 November", "నవంబర్ 19") resolve to a weekday with the
# call's own date (calendar inference is legitimate; guessing a number that was never visible is not).
DOM_MARK = r"(?:ನೇ|ನೆಯ|th|st|nd|rd|\s*तारीख|\s*तारीख़|\s*तारखे|\s*తేదీ|-?ஆம்|\s*தேதி|-?ആം|\s*തീയതി|\s*(?:November|December|Nov|Dec|नवंबर|नोव्हेंबर|నవంబర్|ನವೆಂಬರ್|நவம்பர்|നവംബർ))"
DOM = re.compile(rf"(?<![\d:])([1-9]|[12]\d|3[01]){DOM_MARK}")


def _call_date(prompt: str) -> dt.date | None:
    m = re.search(r"(20\d\d)-(\d\d)-(\d\d)(?=T|\b)", prompt or "")  # ISO datetimes ('2026-11-16T10:00') too
    return dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else None


def calendar_days(text: str, language: str, today: dt.date | None) -> set[str]:
    """Days of the month derivable from a visible WEEKDAY and the call date: the next two occurrences of each weekday
    named in the text (2026-11-22: 'Thursday' on a call made on Monday 16th makes '19' derivable, verify5 SYN-7410BE3A)."""
    if today is None:
        return set()
    out = set()
    for wd in weekdays_in(text or "", weekday_lexicon(language)):
        delta = (wd - today.weekday()) % 7
        for k in (delta, delta + 7):
            out.add(str((today + dt.timedelta(days=k)).day))
    return out


def _dom_weekdays(text: str, today: dt.date | None) -> set[int]:
    if today is None:
        return set()
    out = set()
    days = [int(m.group(1)) for m in DOM.finditer(text or "")]
    # 2026-11-22: a day of the month spoken in words before 'tareekh/tarikh/तारीख' ("atharah tareekh") counts too: Hindi
    # STT renders numbers as words (transcript-format/1), so the digit-only pattern missed visible dates (verify5 SYN-7410BE3A)
    from zen.validation.spoken_numbers import spoken_values
    for m in re.finditer(r"((?:\S+\s+){1,2})(?:tareekh|tarikh|tarik|तारीख|तारीख़)", text or "", re.I):
        days += [int(v) for v, _ in spoken_values(m.group(1))[:1] if 1 <= v <= 31]
    for d in days:
        y, mo = today.year, today.month
        if d < today.day:  # already past this month: the next occurrence
            mo = 1 if mo == 12 else mo + 1
            y += today.month == 12
        try:
            out.add(dt.date(y, mo, d).weekday())
        except ValueError:
            pass
    return out


def _payload(e) -> str:
    return " ".join(filter(None, [e.text, e.raw_text, e.delivered_text,
                                  json.dumps(e.result, ensure_ascii=False) if e.result is not None else None,
                                  json.dumps(e.error, ensure_ascii=False) if e.error is not None else None,
                                  json.dumps(e.arguments, ensure_ascii=False) if e.arguments else None]))


def check_world_claims(t: Trace, r: Any) -> None:
    lex = weekday_lexicon(t.language)
    today = _call_date(t.agent_system_prompt)
    seen_days = weekdays_in(t.agent_system_prompt, lex) | _dates(t.agent_system_prompt)
    seen_ids = _ids(t.agent_system_prompt)
    for e in t.events:
        if e.type in VISIBLE_INPUT or (e.type == "tool_call" and e.phase == "pre_call"):
            p = _payload(e)
            seen_days |= weekdays_in(p, lex) | _dates(p) | _dom_weekdays(p, today)
            seen_ids |= _ids(p)
        elif e.type == "agent_generated":
            said = weekdays_in(e.raw_text or "", lex)
            bad = said - seen_days
            if bad:
                r.err("ungrounded_weekday",
                      f"agent names {[EN[i] for i in sorted(bad)]} but no visible date/input supports that day "
                      f"(visible days: {[EN[i] for i in sorted(seen_days)]})", e.id)
            seen_days |= said
            seen_ids |= _ids(e.raw_text or "")
        elif e.type == "tool_call":
            for k, v in (e.arguments or {}).items():
                if "idempotency" in k:
                    continue
                for s in ([v] if isinstance(v, str) else v if isinstance(v, list) else []):
                    if isinstance(s, str):
                        for m in ID_RE.findall(s):
                            if re.sub(r"[\s-]", "", m) not in seen_ids:
                                r.err("ungrounded_identifier",
                                      f"{e.tool_name}.{k} uses {m}, which the agent has not seen at this point", e.id)
            p = json.dumps(e.arguments or {}, ensure_ascii=False)
            seen_days |= _dates(p)
            seen_ids |= _ids(p)


# ---------------------------------------------------------------- clock-time grounding (incl. superseded promises)
TIME_MARKERS = r"(?:बजे|वाजता|வரைக்கும்|மணிக்கு|மணி|గంటలకు|గంటకు|ಗಂಟೆಗೆ|ಗಂಟೆ|മണിക്ക്|മണി|PM|AM|pm|am|baje|vajta|mani\s*k+u|manikku|mani|o'?\s?clock)"   # fix 2b: romanised Tamil / English forms
DURATION_AFTER = r"\s*(?:नेरम|நேரம்|മണിക്കൂർ|గంటల్లో|గంటల|ಗಂಟೆ ಆದ|hours?|घंटे|तास)"
SPOKEN_TIME = re.compile(rf"(\d{{1,2}})(?::(\d\d))?\s*(?:से\s*\d{{1,2}}\s*)?{TIME_MARKERS}")
# Day-part word immediately before a number also marks a clock time ("సాయంత్రం 6 లోపు", "ಸಂಜೆ 6 ಒಳಗೆ").
DAYPARTS = ("सुबह|सवेरे|दोपहर|शाम|रात|सकाळी|दुपारी|संध्याकाळी|रात्री|காலை|மதியம்|சாயங்காலம்|மாலை|ராத்திரி|இரவு|"
            "ఉదయం|మధ్యాహ్నం|సాయంత్రం|రాత్రి|ಬೆಳಿಗ್ಗೆ|ಮಧ್ಯಾಹ್ನ|ಸಂಜೆ|ರಾತ್ರಿ|രാവിലെ|ഉച്ചയ്ക്ക്|ഉച്ചക്ക്|വൈകുന്നേരം|രാത്രി|"
            "morning|afternoon|evening|night|sayangalam|saayangaalam|maalai|kaalai|mathiyam|raathiri|shaam|subah|dopahar|raat")   # fix 2b: romanised day parts
DAYPART_TIME = re.compile(rf"(?:{DAYPARTS})\s*(\d{{1,2}})(?![\d:,])")
CLOCK = re.compile(r"(?<![\d:])([01]?\d|2[0-3]):([0-5]\d)(?!\d)")  # also inside ISO 'T18:00'
# Spoken hour words 1-12 (customer reference speech and STT often use words, not digits). Draft, unreviewed.
HOUR_WORDS = {
    1: ["एक", "ஒன்று", "ஒரு", "ఒకటి", "ఒక", "ಒಂದು", "ഒന്ന്", "ഒരു"], 2: ["दो", "दोन", "ரெண்டு", "இரண்டு", "రెండు", "ಎರಡು", "രണ്ട്"],
    3: ["तीन", "மூணு", "மூன்று", "మూడు", "ಮೂರು", "മൂന്ന്"], 4: ["चार", "நாலு", "நான்கு", "నాలుగు", "ನಾಲ್ಕು", "നാല്"],
    5: ["पाँच", "पांच", "पाच", "அஞ்சு", "ஐந்து", "ఐదు", "ಐದು", "അഞ്ച്"], 6: ["छह", "छः", "सहा", "ஆறு", "ఆరు", "ಆರು", "ആറ്"],
    7: ["सात", "ஏழு", "ఏడు", "ಏಳು", "ഏഴ്"], 8: ["आठ", "எட்டு", "ఎనిమిది", "ಎಂಟು", "എട്ട്"],
    9: ["नौ", "नऊ", "ஒன்பது", "తొమ్మిది", "ಒಂಬತ್ತು", "ഒമ്പത്"], 10: ["दस", "दहा", "பத்து", "పది", "ಹತ್ತು", "പത്ത്"],
    11: ["ग्यारह", "अकरा", "பதினொன்று", "பதினொரு", "పదకొండు", "ಹನ್ನೊಂದು", "പതിനൊന്ന്"],
    12: ["बारह", "बारा", "பன்னிரண்டு", "పన్నెండు", "ಹನ್ನೆರಡು", "പന്ത്രണ്ട്"],
}
# hour-words/2 (2026-11-23): romanised Hindi hour words, as recognisers write them inside Devanagari text ('रात nau बजे',
# 'saat बजे तक'). Only counted when followed by a time marker, so the verb 'do' or 'ek' alone never becomes an hour.
HOUR_WORDS_ROMAN = {1: ["ek"], 2: ["do"], 3: ["teen", "tin"], 4: ["char", "chaar"], 5: ["paanch", "panch"],
                    6: ["chhe", "chhah", "che"], 7: ["saat", "sat"], 8: ["aath", "ath"], 9: ["nau"], 10: ["das", "dus"],
                    11: ["gyarah", "gyara"], 12: ["barah", "bara"]}
# hour-words/3 (GOLD-T1b FINAL, P2001-005): romanised Tamil hour words as the STT channel writes them ('aaru manikku' = 6 o'clock);
# counted only before a time marker, like the Hindi ones
for _h, _ws in {1: ["onnu"], 2: ["rendu", "randu"], 3: ["moonu"], 4: ["naalu"], 5: ["anju", "ainthu"],
                6: ["aaru"], 7: ["ezhu"], 8: ["ettu"], 9: ["onbathu", "ombadhu"], 10: ["paththu", "pathu"],
                11: ["pathinonnu", "padhinoru"], 12: ["panniradu", "pannendu"]}.items():
    HOUR_WORDS_ROMAN[_h] = HOUR_WORDS_ROMAN[_h] + _ws
for _h, _ws in HOUR_WORDS_ROMAN.items():
    HOUR_WORDS[_h] = HOUR_WORDS[_h] + _ws
_WORD2H = {w: h for h, ws in HOUR_WORDS.items() for w in ws}
WORD_TIME = re.compile(r"(?<![A-Za-z])(" + "|".join(sorted(map(re.escape, _WORD2H), key=len, reverse=True)) + r")\s*" + TIME_MARKERS)
DELIVERY = re.compile(r"promised_delivery['\"]?\s*:\s*['\"]([^'\"]+)['\"]")


def _hours_visible(text: str) -> set[int]:
    hs = {int(h) for h, _ in CLOCK.findall(text)}
    for m in WORD_TIME.finditer(text):
        if not re.match(DURATION_AFTER, text[m.end():]):
            hs.add(_WORD2H[m.group(1)])
    for m in SPOKEN_TIME.finditer(text):
        if not re.match(DURATION_AFTER, text[m.end():]):
            hs.add(int(m.group(1)))
    return hs | {h % 12 for h in hs} | {h + 12 for h in hs if h < 12}


def _delivery_hours(text: str) -> set[int]:
    out = set()
    for v in DELIVERY.findall(text):
        out |= _hours_visible(v)
    return out


def check_time_claims(t: Trace, r: Any) -> None:
    """Clock times the agent states must be visible (system prompt, tool data, customer input, own speech).
    A delivery time replaced by a later tool result is *superseded* and no longer grounds a claim."""
    general = _hours_visible(DELIVERY.sub("", t.agent_system_prompt))
    delivery = _delivery_hours(t.agent_system_prompt)
    stale: set[int] = set()
    for e in t.events:
        if e.type in VISIBLE_INPUT or (e.type == "tool_call" and e.phase == "pre_call"):
            p = _payload(e)
            new = _delivery_hours(p)
            if new and new != delivery:
                stale |= delivery - new
                delivery = new
            general |= _hours_visible(DELIVERY.sub("", p))
        elif e.type == "agent_generated":
            text = e.raw_text or ""
            said, proposed = set(), set()
            for m in list(SPOKEN_TIME.finditer(text)) + list(DAYPART_TIME.finditer(text)):
                if re.match(DURATION_AFTER, text[m.end():]):
                    continue
                h = int(m.group(1))
                if 0 < h <= 23:
                    # a time inside a question is the agent PROPOSING it ("6 बजे ठीक रहेगा?"), not claiming a fact (2026-11-22)
                    nxt = re.search(r"[।.!?]", text[m.end():])
                    (proposed if nxt and nxt.group(0) == "?" else said).add(h)
            for h in said:
                if h in delivery or h in general:
                    continue
                code = "stale_time_claim" if h in stale else "ungrounded_time"
                r.err(code, f"agent states {h} o'clock; " + (
                    "that was the delivery promise before a tool result replaced it" if h in stale
                    else "no visible record, tool result or customer input supports it"), e.id)
            general |= said | proposed


# ---------------------------------------------------------------- explicit temporal constraints ("after 6")
# Marker words that follow (Indic) or precede (English) a clock time. Draft lexicon; native review pending.
AFTER = r"(?:के बाद|बाद में|नंतर|च्या नंतर|க்கு அப்புறம்|க்கு பிறகு|க்கு மேல|తర్వాత|ತರ್ವಾತ|ನಂತರ|ಆದ್ಮೇಲೆ|ಮೇಲೆ|കഴിഞ്ഞ്|ശേഷം)"
BEFORE = r"(?:से पहले|के पहले|पूर्वी|च्या आधी|க்கு முன்னாடி|க்கு முன்|ముందు|ಮುಂಚೆ|ಮೊದಲು|മുമ്പ്|മുൻപ്)"
EVENING = r"(?:शाम|रात|संध्याकाळी|रात्री|சாயங்காலம்|மாலை|ராத்திரி|இரவு|సాయంత్రం|రాత్రి|ಸಂಜೆ|ರಾತ್ರಿ|വൈകുന്നേരം|രാത്രി|evening|night|pm)"
SCHEDULING_ARGS = ("when", "time", "slot_time", "callback_time")


# Romanised Hindi (2026-11-22): production Hindi STT is ~84% Latin script and transcript-format/1 follows it, so a
# constraint like "shaam 7 baje ke baad" was never parsed (the check failed OPEN). Word-bounded; draft, native review pending.
ROMAN_HOUR = {"ek": 1, "do": 2, "teen": 3, "tin": 3, "char": 4, "chaar": 4, "paanch": 5, "panch": 5, "chhe": 6, "chhah": 6, "che": 6,
              "saat": 7, "sat": 7, "aath": 8, "ath": 8, "nau": 9, "das": 10, "gyarah": 11, "gyaarah": 11, "barah": 12, "baarah": 12}
ROMAN_AFTER = r"(?:ke\s+baad|ke\s+bad|baad\s+mein|baad|bad\s+me)"
ROMAN_BEFORE = r"(?:se\s+pehle|se\s+pahle|ke\s+pehle|se\s+pehele)"
ROMAN_EVENING = r"(?:shaam|sham|raat|rat)"


TEMPORAL_VERSION = "temporal-constraints/3"   # /3 (owner fix 6, 2026-12-01): constraints tied to the clause/action they concern
# temporal-constraints/2 (2026-11-22). Semantics (user decision): after X = strictly later; at-or-after / from X = X allowed;
# before X = strictly earlier; by / until X = X allowed. Forms: Devanagari, romanised and mixed-script Hindi ("chhe के बाद").
# Daypart: an hour 1-11 takes the daypart said with it; otherwise the daypart of the immediately preceding turn(s), and the
# basis is recorded (verify5 SYN-7410BE3A: "शाम को ...?" then "सात बजे के बाद"; SYN-9D740A72: agent "शाम 6 बजे के बाद",
# customer "chhe के बाद ठीक"). Nothing is inferred beyond what was said in those turns.
_K = {"after": ("after", "strictly later"), "from": ("at or after", "X allowed"), "before": ("before", "strictly earlier"), "by": ("by", "X allowed")}
DEV_MARK = [("from", r"(?:या\s+उसके\s+बाद|से\s+(?!पहले)(?=\s|$|[,।]))"), ("after", r"(?:के\s+बाद|बाद\s+में)"),
            ("before", r"(?:से\s+पहले|के\s+पहले)"), ("by", r"(?:तक)")]
ROM_MARK = [("from", r"(?:ya\s+uske\s+baad|onwards|se\b(?!\s+(?:pehle|pahle|pehele)))"), ("after", r"(?:ke\s+baad|ke\s+bad|baad\s+mein|baad|bad\s+me)"),
            ("before", r"(?:se\s+pehle|se\s+pahle|ke\s+pehle|se\s+pehele)"), ("by", r"(?:tak)")]
MORNING = r"(?:सुबह|सवेरे|\bsubah\b|\bsavere\b|\bmorning\b|\bam\b|\ba\.m\.)"
_EVE = ROMAN_EVENING + "|" + EVENING


def _hour(raw: str) -> int:
    r = raw.lower()
    return int(r) if r.isdigit() else ROMAN_HOUR.get(r) or _WORD2H.get(raw)


def _constraints(text: str, context: str = "") -> list[tuple[str, int]]:
    """[(kind, hour24)] stated in one transcript; kind in after | from | before | by (see TEMPORAL_VERSION)."""
    return [(c["kind"], c["hour"]) for c in constraints_detailed(text, context)]


def constraints_detailed(text: str, context: str = "") -> list[dict]:
    out, seen = [], set()
    words = sorted(list(map(re.escape, _WORD2H)) + list(ROMAN_HOUR), key=len, reverse=True)
    num = r"(?<![\w\d])(\d{1,2}|" + "|".join(words) + r")(?![\w\d])"
    tm = r"(?:\s*(?:" + TIME_MARKERS + r"|बजे|bje))?"
    for kind, mark in DEV_MARK + ROM_MARK:
        for m in re.finditer(num + tm + r"\s*(?:ke\s+|के\s+)?" + mark, text or "", re.I):
            h = _hour(m.group(1))
            if h is None or not 1 <= h <= 23:
                continue
            if kind == "after" and re.match(r"\s*(?:din|दिन|minute|मिनट|ghante|घंटे|hafte|हफ्ते|saal|साल|tarikh|tareekh|तारीख)", text[m.end(1):]):
                continue
            pre, post = text[max(0, m.start() - 25): m.start()], text[m.end(): m.end() + 12]
            basis = "own words"
            if h < 12:
                if re.search(_EVE, pre + " " + post, re.I):
                    h += 12; basis = "daypart in the same utterance"
                elif re.search(MORNING, pre + " " + post, re.I):
                    basis = "morning in the same utterance"
                elif context and re.search(_EVE, context, re.I) and not re.search(MORNING, context, re.I):
                    h += 12; basis = "daypart from the preceding turn"
            if (kind, h) in seen:
                continue
            seen.add((kind, h)); out.append({"kind": kind, "hour": h, "basis": basis, "phrase": m.group(0), "topic": clause_topic(text or "", m.group(0))})
    return out


# temporal-constraints/3 (owner fix 6, GOLD-T5 010): a constraint belongs to the clause it was said in. A clause about another action
# ("छह बजे तक मिलेगी?" = will the CAR be ready by six) never constrains a callback. No action cue -> applies to any scheduling tool (as /2).
TOPIC_CUES = {
    "callback": r"(?:call|कॉल|कॉल\s*बैक|callback|phone|फ़ोन|फोन|ring|baat|बात|सम्पर्क|संपर்க|அழை|கால்|போன்)",
    "appointment": r"(?:slot|स्लॉट|appointment|अपॉइंटमेंट|service|सर्विस|aana|aaunga|aaungi|आना|आऊंगा|आऊँगा|आऊंगी|drop|ड्रॉप|छोड़|book|बुक|வர|சர்வீஸ்|ஸ்லாட்)",
    "delivery": r"(?:milegi|milega|मिलेगी|मिलेगा|मिल\s+जाएगी|ready|रेडी|tayyar|तैयार|delivery|डिलीवरी|deliver|ho\s+jayegi|हो\s+जाएगी|கிடைக்கும்|ரெடி|டெலிவரி)",
}
TOOL_TOPIC = {"schedule_callback": "callback", "reschedule_appointment": "appointment", "book_appointment": "appointment", "book_service": "appointment",
              "book_test_drive": "appointment", "schedule_delivery": "delivery"}


def clause_topic(text: str, phrase: str) -> str | None:
    """the action the time phrase is about: cues inside the phrase's own clause (split at ? । . ! and 'तो/to/aur/और')."""
    i = (text or "").find(phrase)
    if i < 0: return None
    parts = re.split(r"(?<=[?।.!])|\s(?:तो|to|aur|और)\s", text)
    pos = 0; clause = text
    for p_ in parts:
        if p_ is None: continue
        j = text.find(p_, pos)
        if j <= i < j + len(p_): clause = p_; break
        pos = max(pos, j)
    hits = [k for k, rx in TOPIC_CUES.items() if re.search(rx, clause, re.I)]
    return hits[0] if len(hits) == 1 else None


def violates(kind: str, h: float, hh: float) -> bool:
    return (kind == "after" and hh <= h) or (kind == "from" and hh < h) or (kind == "before" and hh >= h) or (kind == "by" and hh > h)


def check_temporal_constraints(t: Trace, r: Any) -> None:
    """A scheduling action must respect the latest explicit time constraint the customer stated (temporal-constraints/2).
    Only explicit, parseable constraints are checked; the basis for a daypart taken from context is reported."""
    active: list[dict] = []
    recent: list[str] = []
    for e in t.events:
        if e.type == "stt_final":
            found = constraints_detailed(e.text or "", " ".join(recent[-2:]))
            if found:
                active = found  # a newer explicit constraint supersedes older ones
            recent.append(e.text or "")
        elif e.type == "agent_generated":
            recent.append(e.raw_text or "")
        elif e.type == "tool_call" and active:
            for k in SCHEDULING_ARGS:
                v = (e.arguments or {}).get(k)
                if not isinstance(v, str):
                    continue
                m = re.search(r"T(\d\d):(\d\d)", v)
                if not m:
                    continue
                hh = int(m.group(1)) + int(m.group(2)) / 60
                ttopic = TOOL_TOPIC.get(e.tool_name or "")
                for c in active:
                    if c.get("topic") and ttopic and c["topic"] != ttopic:     # temporal-constraints/3: another action's constraint
                        continue
                    if violates(c["kind"], c["hour"], hh):
                        r.err("temporal_constraint_violated", f"{e.tool_name}.{k}={v} but the customer asked for "
                              f"{_K[c['kind']][0]} {c['hour']}:00 ({_K[c['kind']][1]}; '{c['phrase']}'; daypart: {c['basis']}) "
                              f"[{TEMPORAL_VERSION}]", e.id)


# ---------------------------------------------------------------- free-text fields must reflect what the CUSTOMER said
FREE_TEXT_ARGS = ("reason",)  # notes/descriptions summarise speech in English: translation cannot be checked lexically (critic)
GENERIC = {"customer", "request", "requested", "requests", "cancel", "cancellation", "cancelled", "booking", "wants",
           "asked", "call", "callback", "said", "informed", "regarding", "about", "with", "that", "this", "from", "their",
           "please", "service", "complaint", "reopen", "reopened", "issue", "again", "still", "after"}


def check_free_text_grounding(t: Trace, r: Any) -> None:
    """Free-text arguments of state-changing tools are records of what the customer said. A motive or detail with no
    support in the customer's own words (any script) is flagged: the generator tends to invent plausible reasons."""
    from zen.linguistics.translit import same_word_across_scripts
    from zen.registries.domain import load_tools
    mutating = {n for n, s_ in load_tools(t.domain).items() if s_.mutating}
    said: list[str] = []
    for e in t.events:
        if e.type == "stt_final":
            said += [w.strip(".,?!।").lower() for w in (e.text or "").split()]
        elif e.type == "tool_call" and e.tool_name in mutating:
            for k in FREE_TEXT_ARGS:
                v = (e.arguments or {}).get(k)
                if not isinstance(v, str):
                    continue
                words = [w.strip(".,;:()").lower() for w in v.split()]
                content = [w for w in words if len(w) >= 4 and w not in GENERIC and not w.isdigit()]
                if not content:
                    continue
                supported = [w for w in content if any(w == x or same_word_across_scripts(w, x) for x in said)]
                if len(supported) < max(1, len(content) // 3):
                    r.warn("free_text_not_from_customer", f"{e.tool_name}.{k}={v!r}: no support in the customer's own words "
                           f"(supported: {supported}); record what was said, or 'customer request'", e.id)
