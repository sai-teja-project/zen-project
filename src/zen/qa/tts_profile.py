"""tts-profile/1 check for agent speech. Hard checks: markup, symbols, ASCII digits, romanised Hindi. Length is report-only."""
from __future__ import annotations

import re

VERSION = "tts-profile/1"
MARKUP = re.compile(r"(\*\*|__|`|^\s*#+\s|^\s*[-*•]\s|^\s*\d+[.)]\s|\[[^\]]*\]\()", re.M)
SYMBOLS = re.compile(r"[₹$%&/@#=+<>|~^\\_*{}\[\]]")
# unmistakable romanised Hindi function words (none is an ordinary English word)
ROMAN_HI = set("hai hain hoon haan nahi nahin kya kyun aap aapka aapki aapke aapko mera meri mujhe hum humara hamara yeh woh kaise kab kahan "
               "kitna kitne ji bhi toh lekin aur kar karna karke karenge raha rahi rahe hoga hogi gaya gayi liye wala wali theek achha accha "
               "bilkul abhi phir mein ka ki ke ko se par rupaye namaste dhanyavaad shukriya".split()) - {"par", "se", "ki", "ka", "ke", "ko", "kar", "hum", "mein"}
PROMPT = """

HOW YOUR WORDS ARE VOICED (tts-profile/1; a text-to-speech engine reads exactly what you write):
- Hindi words in Devanagari; English words (service, booking, slot, EMI) in Latin letters. Never Hindi in Latin letters.
- NO digits anywhere. Write numbers as spoken words: amounts and quantities the Indian way ("ग्यारह हज़ार चार सौ पचास रुपये"),
  dates and times as words ("दस December", "साढ़े तीन बजे"), identifiers and registration numbers one digit at a time
  ("BK दो तीन शून्य एक", "MH एक दो KX चार पाँच शून्य सात").
- No symbols (₹ % / & -) and no formatting, lists or brackets. Tool arguments keep their exact normal form."""


def check(text: str, language: str = "hi-IN") -> list[dict[str, str]]:
    t = (text or "").replace("<end_call/>", "")
    out = []
    if MARKUP.search(t):
        out.append({"code": "tts_markup", "message": "formatting or list markers would be read aloud"})
    if SYMBOLS.search(re.sub(r"<[^>]{0,20}/>", "", t)):
        out.append({"code": "tts_symbols", "message": "symbols are not speakable; write the word"})
    if re.search(r"\d", t):
        out.append({"code": "tts_ascii_digits", "message": "digits are not allowed; write numbers as spoken words, identifiers digit by digit"})
    if (language or "").startswith("hi"):
        import os
        eng = os.environ.get("ZEN_VALIDATOR_FIX") == "1" and not re.search(r"[\u0900-\u097f]", t)      # a whole-English line: the honorific "ji" is not romanised Hindi
        bad = sorted({w for w in re.findall(r"[A-Za-z]+", t.lower()) if w in ROMAN_HI and not (eng and w == "ji")})
        if bad:
            out.append({"code": "tts_romanised_hindi", "message": "Hindi words must be in Devanagari: " + ", ".join(bad[:6])})
    return out
