"""caller-drift-guard/2 (owner 2026-12-01, fix at source: 17 of 26 rejected GOLD-T5 attempts were this guard). Decides whether a caller
turn must be redone because it ignored a request for a VALUE.

v1 fired on any agent line with a "?" and a loose word ("booking", "please tell", "id") when the reply held no digit, so ordinary yes/no
answers and short replies were rejected. v2 fires only when one sentence of the agent line both asks for something (request marker) and
names a value the caller supplies (a number or id), and the reply supplies no value, is not itself a question (clarification is correct)
and does not hold or decline."""
from __future__ import annotations

import re

VERSION = "caller-drift-guard/2"
VALUE_NOUN = re.compile(r"\bnumber\b|नंबर|नम्बर|நம்பர்|எண்|\bid\b|आईडी|ஐடி|\bregistration\b|रजिस्ट्रेशन|ரெஜிஸ்ட்ரேஷன்", re.I)
REQUEST = re.compile(r"बताइए|बताइये|बताएँ|बताएं|बता दीजिए|बता दीजिये|बताना|क्या है|சொல்லுங்க|சொல்ல முடியுமா|என்ன|\btell\b|\bshare\b|\bgive\b|\bwhat\b", re.I)
HOLD_OR_DECLINE = re.compile(r"रुकिए|रुकिये|ज़रा|जरा|एक मिनट|ek minute|one (?:minute|second|sec)|\bwait\b|\bhold\b|देखता|देखती|पता नहीं|नहीं पता|याद नहीं|"
                             r"नहीं है|இருங்க|ஒரு நிமிஷம்|பாக்கறேன்|தெரியல|ஞாபகம் இல்ல|\bdon'?t (?:have|know|remember)\b", re.I)
QUESTION = re.compile(r"\?|क्यों|क्या |कौन ?सा|किस(?:का|की|के)?\b|ஏன்|எதுக்கு|எந்த|என்ன ")
NUMBER_WORD = re.compile(r"\b(?:zero|one|two|three|four|five|six|seven|eight|nine|double|triple|oh)\b|शून्य|ज़ीरो|जीरो|एक|दो|तीन|चार|पांच|पाँच|छह|छे|सात|आठ|नौ|"
                         r"डबल|ட்ரிபிள்|டபுள்|ஜீரோ|ஒண்ணு|ஒன்று|ரெண்டு|இரண்டு|மூணு|மூன்று|நாலு|நான்கு|அஞ்சு|ஐந்து|ஆறு|ஏழு|எட்டு|ஒன்பது", re.I)
SENTENCE = re.compile(r"[^.?!।]*[.?!।]?")


def asks_for_value(agent_line: str) -> bool:
    return any(VALUE_NOUN.search(s) and REQUEST.search(s) for s in SENTENCE.findall(agent_line or "") if s.strip())


def gives_value(utterance: str) -> bool:
    return bool(re.search(r"\d|[A-Z]{2,}", utterance or "") or len(NUMBER_WORD.findall(utterance or "")) >= 2)


def must_answer_first(agent_line: str | None, utterance: str) -> bool:
    if not agent_line or not asks_for_value(agent_line) or gives_value(utterance):
        return False
    return not (QUESTION.search(utterance or "") or HOLD_OR_DECLINE.search(utterance or ""))


def hangup_is_premature(pending_beat_kind: str | None, goal_done: bool, drop_planned: bool, generic: frozenset | set) -> bool:
    """owner 2026-12-01 (b): a caller hang-up is natural once the call's goal action (or a hand-off) is done, or when a drop was planned, or when only
    generic beats remain. It is premature only while a non-generic beat is still pending AND the goal is not done."""
    return bool(pending_beat_kind) and pending_beat_kind not in generic and not goal_done and not drop_planned
