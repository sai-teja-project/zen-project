"""Realism controls enforced in code (realism-enforce/1, 2026-11-24). All off by default.
ZEN_SPEECH_NORMALIZER=1  agent speech -> spoken words before playback (times, rupees, plates, dates, identifiers). Tool arguments are never touched.
ZEN_AGENT_BREVITY=1      original example turns of real-call length in the GENERATION prompt, and one guarded Flash rewrite of turns over MAX_WORDS."""
from __future__ import annotations

import os
import re

VERSION = "realism-enforce/1"
MAX_WORDS, REWRITE_WORDS = 35, 25
_W = ("शून्य एक दो तीन चार पाँच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस बीस इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस "
      "तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस चालीस इकतालीस बयालीस तैंतालीस चौवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास पचास "
      "इक्यावन बावन तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ इकसठ बासठ तिरसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर "
      "पचहत्तर छिहत्तर सतहत्तर अठहत्तर उन्यासी अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी नवासी नब्बे इक्यानवे बानवे तिरानवे चौरानवे पचानवे "
      "छियानवे सत्तानवे अट्ठानवे निन्यानवे").split()
assert len(_W) == 100
MONTHS = "January February March April May June July August September October November December".split()


def normalizer_on() -> bool:
    return os.environ.get("ZEN_SPEECH_NORMALIZER", "0") == "1"


def brevity_on() -> bool:
    return os.environ.get("ZEN_AGENT_BREVITY", "0") == "1"


def lint_on() -> bool:
    return os.environ.get("ZEN_AGENT_LINT", "0") == "1"


FILLER_Q = re.compile(r"(और कुछ|कुछ और|कोई और|मदद|ठीक है न|ठीक है|सही है|समझ|चलेगा|ठीक रहेगा|जानना चाह)[^।?]{0,25}\?\s*$", re.I)
QUESTION_TARGET = 0.54                                   # owner range 51-58% of agent turns end in a question


def q_draw_on() -> bool:
    return os.environ.get("ZEN_AGENT_QUESTION_DRAW", "0") == "1"


def may_ask(key: str) -> bool:
    import random
    return random.Random(f"{VERSION}|q|{key}").random() < QUESTION_TARGET


INTERNAL = re.compile(r"\b(tool|system|record|records|screen|database|API)\b|सिस्टम|रिकॉर्ड|स्क्रीन", re.I)


def lint(text: str, english_ok: bool = False, may_ask: bool = True) -> list[str]:
    """agent-lint/1: deterministic findings on one spoken turn."""
    body = re.sub(r"<[^>]*>", " ", text).strip(); out = []
    if needs_rewrite(text): out.append("over_35_words")
    if INTERNAL.search(body): out.append("internal_word")
    if not english_ok and any(len(re.findall(r"[A-Za-z]{2,}", s)) >= 3 and not re.search(r"[\u0900-\u097f]", s) for s in re.split(r"[।?!]|\.(?:\s|$)", body)): out.append("english_only_sentence")
    if not may_ask and FILLER_Q.search(body) and not (READBACK.search(body) and _facts(body)): out.append("filler_question")
    if body.count("?") >= 2: out.append("two_questions")
    return out


FIX = {"over_35_words": "say it in at most 25 words", "internal_word": "do not mention a tool, system, record or screen; say what you know or do not know",
       "english_only_sentence": "say every sentence in ordinary spoken Hindi (English nouns are fine)", "filler_question": "drop the closing question and end on the statement", "two_questions": "ask only the one question that matters now"}


def words(n: int) -> str:
    if n < 100:
        return _W[n]
    out = []
    for s, w in ((10_000_000, "करोड़"), (100_000, "लाख"), (1000, "हज़ार"), (100, "सौ")):
        q, n = divmod(n, s)
        if q:
            out.append(f"{words(q)} {w}")
    return " ".join(out + ([_W[n]] if n else []))


def digits(s: str) -> str:
    return " ".join(_W[int(c)] for c in s)


def clock(h: int, m: int, part: str = "") -> str:
    h12 = h % 12 or 12
    if m == 0: t = f"{_W[h12]} बजे"
    elif m == 30: t = {1: "डेढ़ बजे", 2: "ढाई बजे"}.get(h12, f"साढ़े {_W[h12]} बजे")
    elif m == 15: t = f"सवा {_W[h12]} बजे"
    elif m == 45: t = f"पौने {_W[h12 % 12 + 1]} बजे"
    else: t = f"{_W[h12]} बजकर {_W[m]} मिनट"
    return f"{part} {t}".strip()


def daypart(h: int) -> str:
    return "सुबह" if 4 <= h < 12 else "दोपहर" if 12 <= h < 16 else "शाम" if 16 <= h < 20 else "रात"


def _time(m) -> str:
    h, mi, ap = int(m.group(1)), int(m.group(2) or 0), (m.group(3) or "").lower().replace(".", "")
    if h > 23 or mi > 59:
        return m.group(0)
    if ap:
        h = h % 12 + (12 if ap == "pm" else 0)
    said = re.search(r"(सुबह|दोपहर|शाम|रात)\s*$", m.string[: m.start()])       # never say the day part twice, never invent one
    return clock(h, mi, "" if said or not (ap or h > 12) else daypart(h))


def _plate(m) -> str:
    return ", ".join(x for x in (" ".join(m.group(1).upper()), digits(m.group(2)), " ".join(m.group(3).upper()), digits(m.group(4))) if x)


def speak(text: str) -> str:
    """Deterministic spoken form; values never change. Markup such as <end_call/> is left alone."""
    return "".join(p if p.startswith("<") else _speak(p) for p in re.split(r"(<[^>]*>)", text))


def _speak(t: str) -> str:
    if not re.search(r"\d", t):
        return t
    t = re.sub(r"\b([A-Za-z]{2})[ -]?(\d{1,2})[ -]?([A-Za-z]{1,3})[ -]?(\d{4})\b", _plate, t)
    t = re.sub(r"\b(20\d\d)-(\d\d)-(\d\d)(?:T\S+)?", lambda m: f"{words(int(m.group(3)))} {MONTHS[int(m.group(2)) - 1]}" if 1 <= int(m.group(2)) <= 12 else m.group(0), t)
    t = re.sub(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+(" + "|".join(x[:3] + r"\w*" for x in MONTHS) + r")\b", lambda m: f"{words(int(m.group(1)))} {m.group(2)}", t)
    t = re.sub(r"\b(\d{1,2})[:.](\d{2})\s*([AaPp]\.?[Mm]\b\.?)?(?:\s*बजे)?", lambda m: _time(m) if ":" in m.group(0) or m.group(3) or "बजे" in m.group(0) else m.group(0), t)
    t = re.sub(r"\b(\d{1,2})()\s*([AaPp]\.?[Mm])\b\.?(?:\s*बजे)?", _time, t)
    t = re.sub(r"\b(\d{1,2})()()\s*बजे", _time, t)
    num = lambda s: words(int(s.replace(",", "")))
    t = re.sub(r"(?:₹|Rs\.?|INR)\s*(\d[\d,]*)(?:\.00?)?(?!\.?\d)(?:\s*(?:रुपये|रुपए|rupees))?", lambda m: f"{num(m.group(1))} रुपये", t)
    t = re.sub(r"\b([A-Za-z]{1,5})-?(\d{2,})\b", lambda m: " ".join(m.group(1).upper()) + " " + digits(m.group(2)), t)      # BK-2301
    t = re.sub(r"(?<![\d,])(\d{10})(?![\d,])", lambda m: digits(m.group(1)), t)
    t = re.sub(r"(?<=\d)\s*%", " percent", t)
    t = re.sub(r"(\d[\d,]*)\.(\d+)", lambda m: f"{num(m.group(1))} point {digits(m.group(2))}", t)
    return re.sub(r"\d[\d,]*\d|\d", lambda m: num(m.group(0)) if len(m.group(0).replace(",", "")) < 10 else digits(m.group(0).replace(",", "")), t)


# Written for this project (no production text); 18 lines of 2-29 words, median 14: shorter than the cleaned generation-half agent median of 19, on purpose.
EXAMPLES = """
HOW LONG REAL TURNS ARE (length only: never reuse these facts; say only what this call's records and tools support)
- जी, बताइए।
- हाँ जी, बिल्कुल।
- एक मिनट, अभी देख लेता हूँ।
- ठीक है, शाम वाला slot रख दूँ?
- जी, वो हो गया है।
- कौन सी गाड़ी के लिए बात कर रहे हैं आप?
- माफ़ कीजिए, आवाज़ कट गई थी। आख़िरी वाली बात एक बार फिर बता दीजिए।
- जी, service उसी दिन हो जाएगी। बस गाड़ी सुबह थोड़ा जल्दी छोड़नी पड़ेगी।
- वो slot अब ख़ाली नहीं है। उसके बाद वाला मिल सकता है, चलेगा आपको?
- इसके लिए booking number चाहिए होगा। अगर अभी पास में नहीं है तो गाड़ी का नंबर भी चल जाएगा।
- अभी वहाँ से जवाब नहीं आया, इसलिए मैं confirm नहीं कह सकता। एक बार फिर कोशिश करूँ, या बाद में call करूँ?
- देखिए, ये charge पिछली बार के estimate में नहीं था। जाँच के बाद जोड़ा गया है, और आपकी हाँ के बिना काम शुरू नहीं होगा।
- हाँ, pickup मिल जाएगा। बस उस समय कोई घर पर होना चाहिए, driver गाड़ी की हालत दिखाकर चाबी लेगा।
- मैं समझ रहा हूँ, दो बार आना पड़ा आपको। Complaint फिर से खोल देता हूँ, और manager ख़ुद आपको call करेंगे।
- अभी मुझे आपका payment नहीं दिख रहा। अगर आज ही किया है तो थोड़ा समय लग सकता है, मैं शाम तक फिर देख सकता हूँ।
- ये चीज़ मेरे पास से नहीं हो पाएगी, loan वाली team देखती है। आप चाहें तो मैं अभी उनसे जोड़ देता हूँ, या वो बाद में call कर लें।
- देखिए, delivery की तारीख़ मैं अभी पक्की नहीं बता सकता। पहले documents पूरे होने चाहिए, उसके बाद showroom से तारीख़ तय होकर आपको बता दी जाएगी।
- ठीक है, फिर नमस्कार।
"""

READBACK = re.compile(r"(सही है|ठीक है|confirm|पक्का|कर दूँ|कर दूं|बुक कर|approve)[^।?]{0,30}\?\s*$", re.I)
SAFETY = re.compile(r"\b112\b|एक एक दो|emergency|injury|चोट", re.I)


def n_words(t: str) -> int:
    return len(re.sub(r"<[^>]*>", " ", t).split())


def needs_rewrite(t: str) -> bool:
    body = re.sub(r"<[^>]*>", " ", t).strip()
    if n_words(t) <= MAX_WORDS or SAFETY.search(body):
        return False
    return not (READBACK.search(body) and _facts(body))          # a confirmation read-back states values and asks for a yes


def _facts(t: str) -> set:
    from zen.validation.spoken_numbers import spoken_values
    return {int(v) for v, _ in spoken_values(t)}


def rewrite_problems(old: str, new: str, hits: list[str] | tuple = ("over_35_words",)) -> list[str]:
    p = []
    if not new.strip(): return ["empty"]
    if _facts(old) != _facts(new): p.append("numbers changed")
    if ("<end_call/>" in old) != ("<end_call/>" in new): p.append("end_call changed")
    if "over_35_words" in hits and n_words(new) >= n_words(old): p.append("not shorter")
    left = [h for h in hits if h in lint(new, may_ask="filler_question" not in hits)]
    if left: p.append("still: " + ",".join(left))
    if bool(re.search(r"नहीं|मत\b", old)) != bool(re.search(r"नहीं|मत\b", new)): p.append("negation changed")
    return p


PROMPT = ("Fix this spoken Hindi phone line: {fix}. Keep EVERY fact, number, name, condition, refusal and tool result exactly. Same speaker, gender, "
          "script mix and any <tag/>. Output only the line.\n\n")


async def shorten(client, text: str, ref: str, hits: list[str] | None = None) -> tuple[str, dict]:
    """One guarded rewrite. A rewrite that changes a fact is discarded and the original is kept."""
    from zen.providers.base import LLMRequest
    from zen.schemas.checkpoint import Message
    hits = hits or ["over_35_words"]
    r = await client.complete(LLMRequest(system="You shorten phone lines without changing facts.", stage="brevity_rewrite", max_tokens=4000,
                                         messages=[Message(role="user", content=PROMPT.format(fix="; ".join(FIX[h] for h in hits)) + text)], metadata={"ref": ref}))
    new = (r.text or "").strip(); bad = rewrite_problems(text, new, hits)
    return (text if bad else new), {"version": VERSION, "from": n_words(text), "to": n_words(new), "applied": not bad, "hits": hits, "problems": bad, "original": text, "model": r.model}
