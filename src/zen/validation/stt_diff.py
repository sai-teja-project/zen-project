"""Separate recognition errors from normalisation in (customer reference speech -> STT text).

Normalisation (never an STT-robustness opportunity by itself):
  punctuation, capitalisation, whitespace / word joining, number format (तीन लाख -> 3 लाख, 9,800 -> 9800),
  script rendering of the same word (booking -> బుకింగ్), spelling variants within a script (सर्व्हिस/सर्विस),
  dropped fillers (अं..., umm).
Recognition (what the agent cannot simply read past):
  substitution, omission, insertion, repetition. Their *type* (phonetic, entity, numeric...) is the author's
  declaration; this module only establishes whether a recognition difference exists at all and where.

Deterministic and heuristic. Number words beyond the small lexicon below are classified number_format_unverified
when one side is digits and the other is words (we cannot check the value).
"""
from __future__ import annotations

import difflib
import re
from dataclasses import asdict, dataclass

from zen.linguistics.translit import is_indic, same_word_across_scripts, skeleton
from zen.validation.grounding import HOUR_WORDS

_WORD2NUM = {w: str(n) for n, ws in HOUR_WORDS.items() for w in ws}
FILLERS = {"अं", "अ", "हम्म", "उम्म", "ம்ம்", "அ", "ఆ", "ಅ", "ಹಂ", "ഓ", "അ", "um", "umm", "uh", "hmm", "ah", "er"}
NORMALIZATION = {"punctuation", "capitalization", "whitespace", "number_format", "number_format_unverified",
                 "script_transliteration", "spelling_variant", "disfluency_dropped"}


LOW_CONSEQUENCE = {"near_spelling"}  # recognition errors that rarely make a discriminative STT test on their own


@dataclass
class Diff:
    kind: str
    ref: str
    stt: str

    @property
    def is_recognition(self) -> bool:
        return self.kind not in NORMALIZATION


def _strip(w: str) -> str:
    w = w.strip("।॥")
    return re.sub(r"^[^\wऀ-ൿ]+|[^\wऀ-ൿ]+$", "", w)


def tokens(text: str) -> list[str]:
    out = []
    text = re.sub(r"(?<=[^\W\d])-(?=[^\W\d])", " ", text or "")  # 'workshop-க்கு' == 'workshop க்கு' (IDs like BK-2301 untouched)
    for w in re.sub(r"[()\[\]{}]", " ", text.replace("...", " ").replace("…", " ")).split():
        w = _strip(w)
        if not w:
            continue
        w = w.casefold() if not is_indic(w) else w
        w = re.sub(r"(?<=\d),(?=\d)", "", w)
        out.append(_WORD2NUM.get(w, w))
    return out


def _numeric(w: str) -> bool:
    return bool(re.fullmatch(r"[\d.]+", w))


def _lev1(a: str, b: str) -> bool:
    if abs(len(a) - len(b)) > 1 or a == b:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    s, l = sorted((a, b), key=len)
    return any(l[:i] + l[i + 1:] == s for i in range(len(l)))


def _pair(a: str, b: str) -> str:
    if a == b:
        return "equal"
    if re.fullmatch(r"[a-z]+", a) and re.fullmatch(r"[a-z]+", b) and len(a) >= 4 and _lev1(a, b):
        return "near_spelling"  # a real substitution (Creta -> Greta) but usually trivially recoverable
    if _numeric(a) and _numeric(b):
        return "substitution"  # 2210 vs 2201: a real numeric recognition error
    if _numeric(a) != _numeric(b):
        return "number_format_unverified"
    if same_word_across_scripts(a, b):
        return "script_transliteration"
    if is_indic(a) != is_indic(b) and min(len(a), len(b)) == 1 and max(len(a), len(b)) <= 3:
        return "script_transliteration"  # a spelled letter: O -> ओ
    if is_indic(a) == is_indic(b) and len(skeleton(a)) >= 3 and skeleton(a) == skeleton(b):
        return "spelling_variant"
    return "substitution"


def classify(reference: str, stt: str) -> list[Diff]:
    """All differences, each labelled; punctuation/case/whitespace-only differences are reported once."""
    raw_r, raw_s = (reference or "").strip(), (stt or "").strip()
    a, b = tokens(raw_r), tokens(raw_s)
    diffs: list[Diff] = []
    # fillers are aligned separately so that they never merge with a neighbouring real error
    dropped = [w for w in a if w in FILLERS and w not in b]
    a = [w for w in a if w not in FILLERS]
    b = [w for w in b if w not in FILLERS]
    diffs += [Diff("disfluency_dropped", w, "") for w in dropped]
    if a == b:
        if raw_r != raw_s and not diffs:
            kind = "capitalization" if raw_r.casefold() == raw_s.casefold() else "punctuation"
            diffs.append(Diff(kind, raw_r, raw_s))
        return diffs
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        ra, sb = a[i1:i2], b[j1:j2]
        if op == "equal":
            continue
        if op == "delete":
            for w in ra:
                diffs.append(Diff("disfluency_dropped" if w in FILLERS else "omission", w, ""))
        elif op == "insert":
            for k, w in enumerate(sb):
                prev = b[j1 + k - 1] if j1 + k > 0 else None
                diffs.append(Diff("repetition" if w == prev else "insertion", "", w))
        else:  # replace
            if re.sub(r"[-_]", "", "".join(ra)) == re.sub(r"[-_]", "", "".join(sb)):  # spacing/hyphenation only
                diffs.append(Diff("whitespace", " ".join(ra), " ".join(sb)))
            elif (len(ra) == 1 and len(sb) >= 2 and all(re.match(r"\d", w) for w in sb) and re.match(r"(\d+)", ra[0])
                  and int(re.match(r"(\d+)", ra[0]).group(1)) == sum(int(re.match(r"(\d+)", w).group(1)) for w in sb)):
                diffs.append(Diff("number_segmentation", ra[0], " ".join(sb)))  # 19 -> '10 9' (ten-nine split)
            elif (re.findall(r"\d+", " ".join(ra)) and re.findall(r"\d+", " ".join(sb))
                  and re.findall(r"\d+", " ".join(ra)) != re.findall(r"\d+", " ".join(sb))):
                # different digit values on both sides ('19-ന്' -> '10 ന്'): a recognition error, never formatting
                diffs.append(Diff("number_substitution", " ".join(ra), " ".join(sb)))
            elif any(_numeric(w) for w in sb) and not any(_numeric(w) for w in ra) and all(
                    _numeric(w) or any(r.endswith(w) for r in ra) for w in sb):  # number words -> digits (+ clitics)
                diffs.append(Diff("number_format_unverified", " ".join(ra), " ".join(sb)))
            elif len(ra) == len(sb):
                for x, y in zip(ra, sb):
                    k = _pair(x, y)
                    if k != "equal":
                        diffs.append(Diff(k, x, y))
            elif len(sb) == 1 and len(ra) > 1 and same_word_across_scripts("".join(ra), sb[0]):
                diffs.append(Diff("script_transliteration", " ".join(ra), sb[0]))
            elif len(ra) == 1 and len(sb) > 1 and same_word_across_scripts(ra[0], "".join(sb)):
                diffs.append(Diff("script_transliteration", ra[0], " ".join(sb)))
            else:
                diffs.append(Diff("substitution", " ".join(ra), " ".join(sb)))
    return diffs


def summary(reference: str, stt: str) -> dict:
    d = classify(reference, stt)
    return {"recognition": [asdict(x) for x in d if x.is_recognition],
            "normalization": [asdict(x) for x in d if not x.is_recognition]}
