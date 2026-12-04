"""time-grounding/1 (filter-1 item 4, owner 2026-12-04): a date / time / datetime tool argument must trace to a CALLER utterance or a tool result / the agent-visible records
(never to the current-time reading in the context). Deterministic. Relative days and spoken times are normalised for hi / ta / en. Returns issue strings; [] = grounded."""
from __future__ import annotations

import datetime as dt
import re

from zen.validation.spoken_numbers import heard_values

ISO = re.compile(r"^(\d{4})-(\d{2})-(\d{2})(?:[T ](\d{2}):(\d{2}))?")
REL = {0: r"\btoday\b|\baaj\b|आज|இன்று|inru|indru", 1: r"\btomorrow\b|\bkal\b|कल|நாளை|nalai|naalai", 2: r"day after tomorrow|\bparson\b|\bparso\b|परसों|परसो|நாளைமறுநாள்|நாளன்று|naalaiyadhu"}
WEEKDAY = [r"monday|\bsomvar\b|सोमवार|திங்கள்|thingal", r"tuesday|mangalvar|मंगलवार|செவ்வாய்|sevvai", r"wednesday|budhvar|बुधवार|புதன்|budhan",
           r"thursday|guruvar|veervar|गुरुवार|बृहस्पतिवार|வியாழன்|viyazhan", r"friday|shukravar|शुक्रवार|வெள்ளி|velli", r"saturday|shanivar|शनिवार|சனி|sani", r"sunday|ravivar|itwar|रविवार|इतवार|ஞாயிறு|gnayiru"]
HALF = r"half|साढ़े|साढे|sadhe|saadhe|சாதா|அரை|arai|\b30\b"
QUARTER = {15: r"सवा|sava\b|quarter past|கால்|kaal", 45: r"पौने|paune|quarter to|முக்கால்|mukkal"}


def _now(now_iso: str) -> dt.date | None:
    m = ISO.match(now_iso or "")
    return dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else None


def issues(key: str, val: str, now_iso: str, caller_texts: list[str], sources: str) -> list[str]:
    m = ISO.match(str(val or ""))
    if not m: return []
    y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3)); hh, mm = (int(m.group(4)), int(m.group(5))) if m.group(4) else (None, None)
    try: date = dt.date(y, mo, d)
    except ValueError: return [f"{key}: not a valid date"]
    cust = "\n".join(caller_texts); low = cust.lower(); hv = {v for v, _ in heard_values(cust)}; nums = {int(x) for x in re.findall(r"(?<!\d)\d{1,4}(?!\d)", cust)} | hv
    out = []
    # ---- date: in a tool result / the records, said as a relative day, a weekday, or a day-of-month
    ok_date = f"{y:04d}-{mo:02d}-{d:02d}" in sources
    now = _now(now_iso)
    if not ok_date and now is not None:
        off = (date - now).days
        ok_date = off in REL and bool(re.search(REL[off], low)) or bool(re.search(WEEKDAY[date.weekday()], low)) and 0 <= off <= 7
    if not ok_date: ok_date = d in nums and (mo in nums or d > 12 or bool(re.search(r"\bjan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|जनवरी|फरवरी|मार्च|अप्रैल|मई|जून|जुलाई|अगस्त|सितंबर|अक्टूबर|नवंबर|दिसंबर|ஜனவரி|பிப்ரவரி|மார்ச்|ஏப்ரல்|மே|ஜூன்|ஜூலை|ஆகஸ்ட்|செப்டம்பர்|அக்டோபர்|நவம்பர்|டிசம்பர்", low)))
    if not ok_date and now is not None and date == now and (hh is not None) and any(h in nums or (h % 12 or 12) in nums for h in [hh]): ok_date = True      # implicit today: the caller named only a time of day
    if not ok_date: out.append(f"{key}: the date {date.isoformat()} was not said by the caller and is not in a tool result")
    # ---- time of day
    if hh is not None and not (hh == 0 and mm == 0):
        hm = f"{hh:02d}:{mm:02d}"; ok_time = hm in sources or f"{hh}:{mm:02d}" in sources
        if not ok_time:
            h12 = hh % 12 or 12; hour_said = hh in nums or h12 in nums
            if mm == 0 or (hour_said and re.search(r"when|callback", key, re.I)): ok_time = hour_said          # a callback: the caller names the hour, the agent may pick the minutes
            elif False: pass
            elif mm == 30: ok_time = hour_said and (bool(re.search(HALF, low)) or 30 in nums)
            elif mm in QUARTER: ok_time = hour_said and (bool(re.search(QUARTER[mm], low)) or mm in nums)
            else: ok_time = hour_said and mm in nums
        if not ok_time: out.append(f"{key}: the time {hm} was not said by the caller and is not in a tool result")
    return out
