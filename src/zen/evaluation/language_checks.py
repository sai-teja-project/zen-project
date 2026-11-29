"""Deterministic script / language checks on RAW LLM output (never on TTS-normalised text).

Unicode script alone cannot identify a language (Hindi and Marathi share Devanagari), so language
identity uses each registry's native_markers, and romanised vernacular uses romanized_markers.
Latin-script tokens are allowed: English used as English is the default convention.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from zen.registries.languages import available_languages, load_language

_TOKEN = re.compile(r"[^\s.,!?;:()\"'“”‘’।॥\-—/]+")


@dataclass
class ScriptReport:
    language: str
    native_tokens: int = 0
    latin_tokens: int = 0
    digit_tokens: int = 0
    foreign_script_tokens: list[str] = field(default_factory=list)
    romanized_markers: list[str] = field(default_factory=list)
    sibling_language_markers: dict[str, int] = field(default_factory=dict)
    own_markers: int = 0
    markdown: bool = False

    @property
    def english_share(self) -> float:  # descriptive diagnostic only, never a quality score
        words = self.native_tokens + self.latin_tokens
        return round(self.latin_tokens / words, 3) if words else 0.0

    def script_violations(self) -> list[str]:
        v = []
        if self.foreign_script_tokens:
            v.append(f"tokens in another Indic script: {self.foreign_script_tokens[:5]}")
        if len(self.romanized_markers) >= 2:
            v.append(f"romanised {self.language} words: {self.romanized_markers[:6]}")
        if self.native_tokens == 0 and self.latin_tokens >= 3:
            v.append("no native-script words in a vernacular reply")
        return v

    def language_violations(self) -> list[str]:
        for sib, n in self.sibling_language_markers.items():
            if n >= 2 and n > self.own_markers:
                return [f"reads as {sib} rather than {self.language} ({n} vs {self.own_markers} markers)"]
        return []


def analyze(text: str, language: str) -> ScriptReport:
    prof = load_language(language)
    rep = ScriptReport(language=language)
    rep.markdown = bool(re.search(r"(^|\n)\s*([-*•]|\d+\.)\s|\*\*|__|#{1,6}\s|\[[^\]]+\]\(", text))
    clean = re.sub(r"<[^>]+>", " ", text)  # tags such as <end_call/> are not words
    lower_tokens = []
    for tok in _TOKEN.findall(clean):
        if tok.isdigit() or re.fullmatch(r"[₹$]?[\d,.:]+[%]?", tok):
            rep.digit_tokens += 1
            continue
        letters = [c for c in tok if c.isalpha()]
        if not letters:
            continue
        if all(prof.in_script(c) or not c.isalpha() or unicode_mark(c) for c in tok):
            rep.native_tokens += 1
        elif all(c.isascii() for c in letters):
            rep.latin_tokens += 1
            lower_tokens.append(tok.lower())
        elif any(ord(c) > 0x08FF and not prof.in_script(c) for c in letters):
            rep.foreign_script_tokens.append(tok)
        else:
            rep.native_tokens += 1
    markers = set(prof.romanized_markers)
    rep.romanized_markers = [t for t in lower_tokens if t in markers]
    rep.own_markers = sum(clean.count(m) for m in prof.native_markers)
    for sib in prof.shares_script_with:
        if sib in available_languages():
            rep.sibling_language_markers[sib] = sum(clean.count(m) for m in load_language(sib).native_markers if m not in prof.native_markers)
    return rep


def unicode_mark(c: str) -> bool:
    import unicodedata

    return unicodedata.category(c).startswith("M")


def numbers_in(text: str) -> set[str]:
    """Digit sequences with Indian/Western grouping removed: '24,900' and '24900' -> '24900'."""
    return {re.sub(r"[,\s]", "", m) for m in re.findall(r"\d[\d,]*(?:\.\d+)?", text)}
