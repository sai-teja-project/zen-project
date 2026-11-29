"""romanise/1 (owner item 1, 2026-11-28): the STT channel, not the author, sets the script of recognised caller text. Native-script words
(Devanagari, Tamil) are written the way production ASR romanises them (informal, no diacritics: "haan ji meri gaadi ki service kab
hogi"). English words already in Latin, digits and IDs are untouched. Pure code, deterministic, no model call.
Rules: Hindi inherent 'a' is dropped word-finally and before a final consonant cluster (schwa deletion, simplified); long vowels are
doubled (aa, ee, oo); anusvara/chandrabindu -> 'n'; nukta forms map to their usual spelling (z, f, d). Tamil: pulli kills the vowel;
the common ASR spellings (zh -> l, ṇ/ṉ -> n, ṟ -> r) are used."""
from __future__ import annotations

import re

VERSION = "romanise/1"

# ---- Devanagari
HI_V = {"अ": "a", "आ": "aa", "इ": "i", "ई": "ee", "उ": "u", "ऊ": "oo", "ऋ": "ri", "ए": "e", "ऐ": "ai", "ओ": "o", "औ": "au", "ऑ": "o", "ऍ": "e"}
HI_M = {"ा": "aa", "ि": "i", "ी": "ee", "ु": "u", "ू": "oo", "ृ": "ri", "े": "e", "ै": "ai", "ो": "o", "ौ": "au", "ॉ": "o", "ॅ": "e"}
HI_C = {"क": "k", "ख": "kh", "ग": "g", "घ": "gh", "ङ": "n", "च": "ch", "छ": "chh", "ज": "j", "झ": "jh", "ञ": "n", "ट": "t", "ठ": "th",
        "ड": "d", "ढ": "dh", "ण": "n", "त": "t", "थ": "th", "द": "d", "ध": "dh", "न": "n", "प": "p", "फ": "ph", "ब": "b", "भ": "bh",
        "म": "m", "य": "y", "र": "r", "ल": "l", "व": "v", "श": "sh", "ष": "sh", "स": "s", "ह": "h", "क़": "q", "ख़": "kh", "ग़": "g",
        "ज़": "z", "ड़": "d", "ढ़": "dh", "फ़": "f", "य़": "y"}
NUKTA = {"क": "क़", "ख": "ख़", "ग": "ग़", "ज": "ज़", "ड": "ड़", "ढ": "ढ़", "फ": "फ़"}
HI_X = {"ं": "n", "ँ": "n", "ः": "h", "्": "", "।": ".", "॥": "."}

# ---- Tamil
TA_V = {"அ": "a", "ஆ": "aa", "இ": "i", "ஈ": "ee", "உ": "u", "ஊ": "oo", "எ": "e", "ஏ": "e", "ஐ": "ai", "ஒ": "o", "ஓ": "o", "ஔ": "au"}
TA_M = {"ா": "aa", "ி": "i", "ீ": "ee", "ு": "u", "ூ": "oo", "ெ": "e", "ே": "e", "ை": "ai", "ொ": "o", "ோ": "o", "ௌ": "au"}
TA_C = {"க": "k", "ங": "ng", "ச": "s", "ஞ": "nj", "ட": "d", "ண": "n", "த": "th", "ந": "n", "ப": "p", "ம": "m", "ய": "y", "ர": "r",
        "ல": "l", "வ": "v", "ழ": "l", "ள": "l", "ற": "r", "ன": "n", "ஜ": "j", "ஷ": "sh", "ஸ": "s", "ஹ": "h"}
TA_PULLI = "்"
DEV = re.compile(r"[ऀ-ॿ]+"); TAM = re.compile(r"[஀-௿]+")


def _hindi_word(w: str) -> str:
    syl: list[list[str]] = []                                            # [consonant(s), vowel, inherent?]
    i = 0; n = len(w); lead = ""
    while i < n:
        ch = w[i]
        if i + 1 < n and w[i + 1] == "़" and ch in NUKTA:
            ch = NUKTA[ch]; i += 1
        if ch in HI_C:
            nxt = w[i + 1] if i + 1 < n else ""
            c = HI_C[ch]
            if nxt == "्": lead += c; i += 2; continue
            if nxt in HI_M: syl.append([lead + c, HI_M[nxt], False]); lead = ""; i += 2; continue
            syl.append([lead + c, "a", True]); lead = ""; i += 1; continue
        if ch in HI_V: syl.append([lead, HI_V[ch], False]); lead = ""
        elif ch in ("ं", "ँ"):
            if syl: syl[-1][1] += "n"
        elif ch == "ः":
            if syl: syl[-1][1] += "h"
        i += 1
    if lead: syl.append([lead, "", False])
    # schwa deletion (simplified Hindi rule): an inherent 'a' goes word-finally, and medially when the next syllable has a full vowel
    for k, x in enumerate(syl):
        if not x[2]: continue
        if k == len(syl) - 1 and len(syl) > 1: x[1] = ""
        elif 0 < k < len(syl) - 1 and syl[k + 1][0] and syl[k + 1][1] and not syl[k - 1][2]: x[1] = ""
    out = "".join(c + v for c, v, _ in syl)
    out = re.sub(r"ee$", "i", out); out = re.sub(r"(?<=\w)aa$", "a", out) if len(out) > 3 else out   # ASR: meri, gaadi, kya, aapka
    out = out.replace("nb", "mb").replace("np", "mp")
    out = re.sub(r"een$", "in", out); out = out.replace("oong", "ung")                               # nahin, aaunga
    return out


def _tamil_word(w: str) -> str:
    out: list[str] = []; i = 0; n = len(w)
    while i < n:
        ch = w[i]
        if ch in TA_C:
            nxt = w[i + 1] if i + 1 < n else ""
            out.append(TA_C[ch])
            if nxt in TA_M: out.append(TA_M[nxt]); i += 2; continue
            if nxt == TA_PULLI: i += 2; continue
            out.append("a"); i += 1; continue
        if ch in TA_V: out.append(TA_V[ch])
        elif ch in TA_M: out.append(TA_M[ch])
        i += 1
    s = "".join(out)
    s = s.replace("dd", "tt").replace("ngk", "ng").replace("njs", "nj")            # ASR: veettula, sollunga
    return s


def romanise(text: str, language: str) -> str:
    """Native-script words -> informal Latin; everything else unchanged."""
    if not text:
        return text
    if language == "hi-IN":
        return DEV.sub(lambda m: _hindi_word(m.group(0)), text)
    if language == "ta-IN":
        return TAM.sub(lambda m: _tamil_word(m.group(0)), text)
    return text


def to_script(text: str, language: str, target: str) -> str:
    """Recognised text in the drawn script: 'latin' romanises native words; 'native' and 'mixed' keep the author's native-script words
    (English words stay Latin in every case, as in production)."""
    return romanise(text, language) if target == "latin" else text
