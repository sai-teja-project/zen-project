"""Approximate, script-independent comparison of words across Indic scripts and Latin.

Used only for *classification* (is this STT difference a script rendering of the same word, or a different word?)
and for flagging possible reactions to undelivered speech. It is a heuristic: consonant skeletons compared with a
similarity ratio. It never rewrites text and is never used to score a candidate.

The Brahmic blocks (Devanagari U+0900 ... Malayalam U+0D00) share one layout at 0x80 offsets, so any Indic letter can be
mapped to its Devanagari counterpart and from there to a rough Latin consonant class.
"""
from __future__ import annotations

import difflib
import re

INDIC_START, INDIC_END = 0x0900, 0x0D7F
# Devanagari offset (0..0x7F) -> coarse Latin consonant class. Voicing/aspiration/retroflexion are merged because
# Tamil and code-mixed transliterations do not preserve them.
_CONS = {
    0x02: "n",  # anusvara (बुकिंग -> booking)
    0x15: "k", 0x16: "k", 0x17: "k", 0x18: "k", 0x19: "n",
    0x1A: "c", 0x1B: "c", 0x1C: "j", 0x1D: "j", 0x1E: "n",
    0x1F: "t", 0x20: "t", 0x21: "t", 0x22: "t", 0x23: "n",
    0x24: "t", 0x25: "t", 0x26: "t", 0x27: "t", 0x28: "n", 0x29: "n",
    0x2A: "p", 0x2B: "f", 0x2C: "b", 0x2D: "b", 0x2E: "m",
    0x2F: "",  # य is mostly a glide in loanwords (रियल)
    0x30: "r", 0x31: "r", 0x32: "l", 0x33: "l", 0x34: "l", 0x35: "v",
    0x36: "s", 0x37: "s", 0x38: "s", 0x39: "h",
    0x58: "k", 0x59: "k", 0x5A: "k", 0x5B: "j", 0x5C: "t", 0x5D: "t", 0x5E: "f",
}
_LATIN_MERGE = str.maketrans({"g": "k", "q": "k", "x": "k", "d": "t", "w": "v", "z": "j", "c": "k"})


def is_indic(word: str) -> bool:
    return any(INDIC_START <= ord(ch) <= INDIC_END for ch in word)


def is_latin(word: str) -> bool:
    return bool(re.search(r"[A-Za-z]", word)) and not is_indic(word)


def skeleton(word: str) -> str:
    """Consonant skeleton in a shared coarse alphabet."""
    if is_indic(word):
        word = word.replace("\u0d31\u0d4d\u0d31", "\u0d1f")  # Malayalam റ്റ is /tt/
        word = word.translate({0x0D7A: 0x0D23, 0x0D7B: 0x0D28, 0x0D7C: 0x0D30, 0x0D7D: 0x0D32, 0x0D7E: 0x0D33})  # chillus
        out = []
        for ch in word:
            cp = ord(ch)
            if INDIC_START <= cp <= INDIC_END:
                c = _CONS.get((cp - INDIC_START) % 0x80)
                if c:
                    out.append(c)
        s = "".join(out)
    else:
        w = re.sub(r"[^a-z]", "", word.lower())
        w = re.sub(r"c(?=[eiy])", "s", w)          # office, cancel
        w = re.sub(r"d?g(?=[eiy])", "j", w)       # budget, page
        w = re.sub(r"y(?=[aeiou])|(?<=[aeiou])y", "", w)
        w = w.replace("ph", "f").replace("sh", "s").replace("ch", "c").replace("th", "t").replace("dh", "t").replace("kh", "k").replace("gh", "k").replace("bh", "b")
        s = re.sub(r"[aeiouh]", "", w).translate(_LATIN_MERGE)
    s = s.replace("c", "k")
    return re.sub(r"(.)\1+", r"\1", s)  # collapse geminates (ட்ட, mm)


def same_word_across_scripts(a: str, b: str, threshold: float = 0.75) -> bool:
    """True when a and b are in different scripts and plausibly the same word rendered differently."""
    if is_indic(a) == is_indic(b):
        return False
    sa, sb = skeleton(a), skeleton(b)
    if min(len(sa), len(sb)) < 2:
        return False
    if min(len(sa), len(sb)) == 2:  # too short for a fuzzy match (पैसे vs pads)
        return sa == sb
    return difflib.SequenceMatcher(None, sa, sb).ratio() >= threshold
