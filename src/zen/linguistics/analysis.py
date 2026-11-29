"""Deterministic mining of the native-annotator register corpus (registries/linguistic/colloquial_register.jsonl).

Every pattern is counted over the data and carries the ids of the entries that support it, so that the skills built on
top cite evidence instead of inventing rules. The corpus records AGENT speech only (formal agent phrase -> what people
say); nothing here describes customer behaviour.

Mined, per language:
  segments          formal/colloquial phrase pairs, split on ';' / ',' / numbered items when both sides align
  code_mixing       native word(s) replaced by an English word in Latin script (e.g. ಖಚಿತಪಡಿಸಿ -> confirm)
  light_verbs       English word + native 'do/become' verb (confirm ಮಾಡಿ, check करना, cancel பண்ண) in colloquial forms
  suffix_changes    same stem, different ending (formal -> spoken contraction), e.g. ಮಾತನಾಡುತ್ತಿದ್ದೇನೆ -> ಮಾತಾಡ್ತಿದಿನಿ
  dropped_words     words present in formal, absent in colloquial (politeness markers, connectives)
  native_swaps      native word replaced by a different native word (Sanskritised -> everyday)
  reasons/functions annotator reason categories and communicative functions
"""
from __future__ import annotations

import re
from collections import Counter, defaultdict
from typing import Any

from zen.linguistics.colloquial import RegisterEntry
from zen.linguistics.translit import is_indic

# Native 'do / become / give' verb stems that form conjunct verbs with English nouns/verbs (light verbs).
LIGHT_VERBS = {
    "hi-IN": ["कर", "हो", "दे"], "mr-IN": ["कर", "हो", "दे"], "ta-IN": ["பண்ண", "பண்ணு", "செய்", "ஆகு", "ஆயி"],
    "te-IN": ["చేయ", "చేస", "చేస్త", "అవ", "అయ"], "kn-IN": ["ಮಾಡ", "ಮಾಡಿ", "ಆಗ", "ಆಯ"],
    "ml-IN": ["ചെയ്", "ആക", "ആയ", "ആവ"], "gu-IN": ["કર", "થ"], "bn-IN": ["কর", "হ"],
}
PUNCT = ".,?!।॥:;\"'()[]{}“”‘’—-…/|"


def _words(s: str) -> list[str]:
    return [w.strip(PUNCT) for w in re.split(r"\s+", s or "") if w.strip(PUNCT)]


def segments(e: RegisterEntry) -> list[tuple[str, str]]:
    """Align multi-phrase rows: split both sides the same way; keep pairs only when the counts match."""
    def split(s: str) -> list[str]:
        s = re.sub(r"(?:^|\s)\d+\.\s*", ";", s)
        return [x.strip() for x in re.split(r"[;\n]|,\s", s) if x.strip()]
    f, c = split(e.formal_phrase), split(e.colloquial)
    if len(f) == len(c) and f:
        return list(zip(f, c))
    return [(e.formal_phrase, e.colloquial)] if len(f) <= 1 else []


def _stem_pairs(fw: list[str], cw: list[str]) -> list[tuple[str, str]]:
    out = []
    for a in fw:
        if not is_indic(a) or a in cw:
            continue
        best = None
        for b in cw:
            if not is_indic(b) or a == b:
                continue
            k = 0
            while k < min(len(a), len(b)) and a[k] == b[k]:
                k += 1
            if k >= 2 and (best is None or k > best[0]):
                best = (k, b)
        if best:
            out.append((a, best[1], best[0]))
    return [(a, b) for a, b, _ in out]


def mine(entries: list[RegisterEntry]) -> dict[str, Any]:
    by_lang: dict[str, list[RegisterEntry]] = defaultdict(list)
    for e in entries:
        by_lang[e.language].append(e)
    report: dict[str, Any] = {}
    for lang, es in by_lang.items():
        cm, lv, sfx, drop, swap = Counter(), Counter(), Counter(), Counter(), Counter()
        ev: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
        nseg = 0
        stems = LIGHT_VERBS.get(lang, [])
        for e in es:
            for f, c in segments(e):
                nseg += 1
                fw, cw = _words(f), _words(c)
                latin_new = [w for w in cw if re.fullmatch(r"[A-Za-z][A-Za-z\-]*", w) and w.lower() not in {x.lower() for x in fw}]
                native_gone = [w for w in fw if is_indic(w) and w not in cw]
                if latin_new and native_gone:
                    key = (" ".join(native_gone[:3]), " ".join(latin_new[:3]).lower())
                    cm[key] += 1
                    ev["code_mixing"][f"{key[0]} -> {key[1]}"].append(e.entry_id)
                for i, w in enumerate(cw[:-1]):
                    if re.fullmatch(r"[A-Za-z][A-Za-z\-]*", w) and any(cw[i + 1].startswith(s) for s in stems):
                        stem = next(s for s in stems if cw[i + 1].startswith(s))
                        lv[(w.lower(), stem)] += 1
                        ev["light_verbs"][f"{w.lower()} + {stem}"].append(e.entry_id)
                for a, b in _stem_pairs(fw, cw):
                    k = 0
                    while k < min(len(a), len(b)) and a[k] == b[k]:
                        k += 1
                    pair = (a[k:] or "∅", b[k:] or "∅")
                    sfx[pair] += 1
                    ev["suffix_changes"][f"-{pair[0]} -> -{pair[1]}"].append(e.entry_id)
                for w in fw:
                    if w not in cw and is_indic(w) and not any(w[:2] == x[:2] for x in cw):
                        drop[w] += 1
                        ev["dropped_words"][w].append(e.entry_id)
                if len(fw) == 1 and len(cw) == 1 and is_indic(fw[0]) and is_indic(cw[0]) and fw[0] != cw[0]:
                    swap[(fw[0], cw[0])] += 1
                    ev["native_swaps"][f"{fw[0]} -> {cw[0]}"].append(e.entry_id)
        light_total = sum(lv.values())
        report[lang] = {
            "entries": len(es), "aligned_segments": nseg,
            "reasons": dict(Counter(e.reason_category for e in es).most_common()),
            "functions": dict(Counter(f for e in es for f in e.functions).most_common()),
            "domains": dict(Counter(e.source_domain for e in es).most_common()),
            "colloquial_has_latin_share": round(sum(bool(re.search(r"[A-Za-z]", e.colloquial)) for e in es) / max(1, len(es)), 3),
            "code_mixing_top": [(f"{a} -> {b}", n) for (a, b), n in cm.most_common(40)],
            "light_verb_total": light_total,
            "light_verbs_top": [(f"{a} + {s}", n) for (a, s), n in lv.most_common(40)],
            "suffix_changes_top": [(f"-{a} -> -{b}", n) for (a, b), n in sfx.most_common(40)],
            "dropped_words_top": drop.most_common(40),
            "native_swaps_top": [(f"{a} -> {b}", n) for (a, b), n in swap.most_common(40)],
            "evidence": {k: {kk: vv[:6] for kk, vv in v.items()} for k, v in ev.items()},
        }
    return report
