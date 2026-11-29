"""Production transcript convention (transcript-format/1, 2026-11-22).

Observable characteristics of production CUSTOMER transcripts (good-call reference, measured on text only):
punctuation is essentially absent (? . , ! । in <1.5% of turns), and numbers are written as words (digits in 2% of Hindi
turns vs 15-30% in simulation). This module renders recognised text in that convention. It is a FORMATTING convention of
the STT provider's output, not a recognition-error model: no error rates are claimed (no paired audio/transcripts exist).
Recognition-change attribution is computed before formatting, so formatting never counts as a recognition error."""
from __future__ import annotations

import re

from zen.validation.spoken_numbers import to_hi_roman

VERSION = "transcript-format/1"
VERSION_2 = "transcript-format/2"
# transcript-format/2 (2026-11-23), measured on private production samples (aggregates only):
#   automotive sample, 358 calls / 2,157 customer turns: numeric turns written with digits only 94%, number words only 6%;
#   good-call reference, 128 Hindi calls / 984 customer turns: digits only 92%, words only 5%, both 3%.
# The /1 premise ("digits in 2% of Hindi turns") does not hold: digits appear in 15-21% of all customer turns, and the
# /1 rewrite of every digit into romanised words produced forms ('BK-do hazaar teen sau saat') that production never shows.
# /2 keeps digits and identifiers as they are and only drops punctuation (punctuation is absent in production). Stored /1
# traces keep /1 (format_version_of reads the version recorded on the trace).
_PUNCT = re.compile(r"[?.,!।;:\"“”«»]+")


def production_format(text: str, language: str, version: str = "1") -> str:
    t = text
    if str(version) == "2":
        t = re.sub(r"(?<!\d)[.,]|[.,](?!\d)", " ", t)   # keep ',' and '.' inside numbers (3,00,000 / 16.5)
        t = re.sub(r"[?!।;:\"“”«»]+", " ", t)
        return re.sub(r"\s+", " ", t).strip()
    if (language or "").startswith("hi"):
        # identifiers: letters glued to digits are spoken as separate words ("EF2210" -> "EF do hazaar..."); before the
        # 2026-11-22 fix the number words were glued to the letters ("EFdo hazaar"), corrupting the spoken value
        t = re.sub(r"(?<=[A-Za-z])(?=\d)|(?<=\d)(?=[A-Za-z])", " ", t)
        # decimals keep their point, digit by digit, as Hindi STT renders them ("16.5" -> "solah point paanch"); before
        # 2026-11-22 the point was dropped ("16.5 lakh" -> "solah paanch lakh"), changing the amount (verify5 SYN-534BAC7A)
        t = re.sub(r"(\d+)\.(\d+)", lambda m: to_hi_roman(int(m.group(1))) + " point " + " ".join(to_hi_roman(int(c)) if c != "0" else "zero" for c in m.group(2)), t)
        t = re.sub(r"\d[\d,]*", lambda m: to_hi_roman(int(m.group(0).replace(",", ""))) if m.group(0).replace(",", "").isdigit() and len(m.group(0).replace(",", "")) <= 9 else m.group(0), t)
    t = _PUNCT.sub(" ", t)
    return re.sub(r"\s+", " ", t).strip()


def active_version() -> str | None:
    """'1' or '2' from ZEN_TRANSCRIPT_FORMAT; None when formatting is off."""
    import os
    v = os.environ.get("ZEN_TRANSCRIPT_FORMAT", "")
    return v if v in ("1", "2") else None


def format_version_of(trace) -> str:
    """The convention a stored trace was formatted with: recorded in provenance notes from /2 on; older formatted
    traces are /1."""
    notes = (getattr(getattr(trace, "provenance", None), "notes", None) or
             ((trace or {}).get("provenance") or {}).get("notes", []) if isinstance(trace, dict) else
             getattr(getattr(trace, "provenance", None), "notes", None) or [])
    return "2" if any(str(n).startswith(VERSION_2) for n in notes) else "1"
