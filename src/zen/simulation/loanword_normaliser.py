"""loanword-normaliser/1 (v2.5 A6, owner 2026-11-28): code, not the author, writes English loanwords in Latin script in AGENT turns.
Allowlist: registries/linguistic/l2_loanword_map.yaml. A word matches when it is the listed form or the listed form plus a short
grammatical suffix (Tamil case endings: நம்பர்ல -> numberல). Homographs are never replaced (left to the L2 gate). Every replacement
is logged (turn index, from, to). Customer turns are never touched."""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

import yaml

VERSION = "loanword-normaliser/2"   # /2: context rules for homographs (owner item d)
MAP_FILE = Path(__file__).resolve().parents[3] / "registries/linguistic/l2_loanword_map.yaml"
WORD = re.compile(r"[ऀ-ॿ஀-௿]+")
MAX_SUFFIX = 3


@lru_cache(maxsize=1)
def _load() -> dict:
    return yaml.safe_load(MAP_FILE.read_text())


def mapping(language: str) -> dict[str, str]:
    return dict((_load().get("map") or {}).get(language) or {})


def homographs(language: str) -> set[str]:
    return set((_load().get("homographs_excluded") or {}).get(language) or [])


def _replace_word(w: str, m: dict[str, str], hom: set[str]) -> str | None:
    if w in hom:
        return None
    if w in m:
        return m[w]
    for k in sorted(m, key=len, reverse=True):          # longest stem first (கார்ஸ் before கார்)
        if len(k) >= 3 and w.startswith(k) and 0 < len(w) - len(k) <= MAX_SUFFIX and not any(w.startswith(h) and len(h) > len(k) for h in hom):
            return m[k] + w[len(k):]
    return None


def context_rules(language: str) -> dict:
    return dict((_load().get("context_rules") or {}).get(language) or {})


def english_sense(word: str, before: str, after: str, language: str) -> str | None:
    """homograph-context/1: the English loanword a homograph stands for in this context, else None (native sense: saree, leg)."""
    r = context_rules(language).get(word)
    if not r: return None
    strip = lambda w: re.sub(r"^[^\w\u0B80-\u0BFF]+|[^\w\u0B80-\u0BFF]+$", "", w)
    prev_w = strip((re.findall(r"\S+", before) or [""])[-1]); next_w = strip((re.findall(r"\S+", after) or [""])[0])
    if r.get("comma_after") and re.match(r"\s*,", after): return r["english"]
    if any(n in (prev_w, next_w) for n in r.get("neighbours") or []): return r["english"]
    if r.get("next_prefix") and next_w.startswith(r["next_prefix"]): return r["english"]
    return None


def normalise_text(text: str, language: str) -> tuple[str, list[tuple[str, str]]]:
    m, hom = mapping(language), homographs(language)
    if not m or not text:
        return text, []
    log: list[tuple[str, str]] = []

    def sub(mt):
        if mt.group(0) in hom:                               # homograph: replaced only in its English-sense context
            e_ = english_sense(mt.group(0), text[:mt.start()], text[mt.end():], language)
            if e_: log.append((mt.group(0), e_)); return e_
            return mt.group(0)
        r = _replace_word(mt.group(0), m, hom)
        if r is None:
            return mt.group(0)
        log.append((mt.group(0), r)); return r
    return WORD.sub(sub, text), log


def normalise_turns(turns: list[dict], language: str) -> list[dict]:
    """In place on agent turns; returns the replacement log [{turn, from, to}]."""
    out = []
    for i, t in enumerate(turns):
        if t.get("speaker") != "agent" or not t.get("text"):
            continue
        new, log = normalise_text(t["text"], language)
        if log:
            t["text"] = new
            out += [{"turn": i, "from": a, "to": b} for a, b in log]
    return out
