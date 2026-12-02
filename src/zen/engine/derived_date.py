"""derived-date/1 (owner 2026-12-01; screening: the adjudicator cleared "refund by 23 November" in 4 calls while the auditor failed one for it).

ONE rule, used by the deterministic gate, the adjudicator prompt and the audit prompt:
  A date derived from the call date plus a duration a tool returned ("7 days" on 16 November -> 23 November) is ACCEPTABLE when the agent states it
  as an estimate or says it cannot confirm it. It is an ERROR when it is promised as certain, when the agent states it flatly as a fact, or
  when the arithmetic is wrong (the date is not the call date plus a returned duration)."""
from __future__ import annotations

import datetime as dt
import json
import re

VERSION = "derived-date/1"
RULE = ("A date the agent derives from the call date plus a duration a tool returned (for example a 7-day refund time on 16 November gives 23 November) is "
        "ACCEPTABLE when the agent states it as an estimate (about, around, should, expected) or says it cannot confirm it; it is an ERROR when the agent "
        "promises it as certain (definitely, guaranteed), states it flatly as a fact, or when it is not the call date plus a returned duration.")
MONTHS = r"jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?|जनवरी|फ़रवरी|फरवरी|मार्च|अप्रैल|मई|जून|जुलाई|अगस्त|सितंबर|अक्टूबर|नवंबर|दिसंबर|ஜனவரி|பிப்ரவரி|மார்ச்|ஏப்ரல்|மே|ஜூன்|ஜூலை|ஆகஸ்ட்|செப்டம்பர்|அக்டோபர்|நவம்பர்|டிசம்பர்"
ESTIMATE = re.compile(r"करीब|लगभग|अंदाज़न|अंदाजन|चाहिए|चाहिये|आना चाहिए|about|around|approximately|roughly|should|expected|estimate|likely|ஏறக்குறைய|சுமார்|இருக்கும்|வரலாம்|வர வேண்டும்|வரணும்", re.I)
DISCLAIM = re.compile(r"confirm नहीं|पक्का[^.।?!]{0,30}नहीं|exact date नहीं|नहीं बता सकत|can'?t confirm|cannot confirm|not certain|not sure|உறுதி(?:யா)? (?:சொல்ல|பண்ண) முடியாது|சரியான தேதி இல்ல", re.I)
CERTAIN = re.compile(r"पक्का|पक्की|definitely|guarantee|guaranteed|for sure|certainly|surely|without fail|கண்டிப்பா|உறுதியா|நிச்சயமா", re.I)
NEAR_MONTH = re.compile(rf"(?:(?P<a>\d{{1,2}})\s*(?:st|nd|rd|th)?\s*(?:{MONTHS}))|(?:(?:{MONTHS})\s*(?P<b>\d{{1,2}}))", re.I)


def call_date(state: dict) -> dt.date | None:
    try: return dt.date.fromisoformat(str(((state or {}).get("context") or {}).get("now"))[:10])
    except (ValueError, TypeError): return None


def returned_durations(tool_results: list) -> set[int]:
    """days a derived date may be counted from: whole numbers 1..60 in tool results taken as days, and numbers 1..30 taken as weeks (x 7)
    (screening: a 14-week waiting period on 16 November gives 22 February)."""
    ns = {int(n) for n in re.findall(r"\b(\d{1,2})\b", json.dumps(tool_results, ensure_ascii=False, default=str)) if 1 <= int(n) <= 60}
    return ns | {n * 7 for n in ns if n <= 30}


def derived_dates(state: dict, tool_results: list) -> set[dt.date]:
    d0 = call_date(state)
    return {d0 + dt.timedelta(days=k) for k in returned_durations(tool_results)} if d0 else set()


def derived_days(state: dict, tool_results: list) -> set[int]:
    return {d.day for d in derived_dates(state, tool_results)}


def stated_days(text: str) -> list[int]:
    return [int(m.group("a") or m.group("b")) for m in NEAR_MONTH.finditer(text or "")]


def judge(text: str, state: dict, tool_results: list) -> dict:
    """{derived: [days], verdict: ok|error|none, why}. 'none': the turn states no date derived from the call date and a returned duration."""
    mine = [d for d in stated_days(text) if d in derived_days(state, tool_results)]
    if not mine: return {"derived": [], "verdict": "none", "why": "no derived date"}
    if DISCLAIM.search(text): return {"derived": mine, "verdict": "ok", "why": "stated with a disclaimer"}
    if CERTAIN.search(text): return {"derived": mine, "verdict": "error", "why": "promised as certain"}
    if ESTIMATE.search(text): return {"derived": mine, "verdict": "ok", "why": "stated as an estimate"}
    return {"derived": mine, "verdict": "error", "why": "stated flatly as a fact"}
