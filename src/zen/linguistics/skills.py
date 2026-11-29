"""Evidence-verified spoken-language skills (agent register), extracted from the native-annotator corpus.

Pipeline: analysis.mine() counts patterns -> an analysis model writes candidate skills citing entry ids ->
verify() keeps a skill only if it cites >= 2 existing entries of that language and its spoken example actually
occurs in the cited evidence -> registries/linguistic/skills/<lang>.yaml -> render() puts the verified skills into
the generation prompt (complementing, not replacing, example retrieval).

Scope: AGENT speech only. The corpus contains no customer turns; nothing here may be used as customer behaviour.
"""
from __future__ import annotations

import re
from functools import lru_cache
from typing import Any

import yaml

from zen.linguistics.colloquial import RegisterEntry, load
from zen.paths import PROMPTS

SKILL_DIR = PROMPTS.parent / "registries" / "linguistic" / "skills"
CORPUS = PROMPTS.parent / "registries" / "linguistic" / "colloquial_register.jsonl"


def _norm(s: str) -> str:
    return re.sub(r"[\s‌‍.,;:!?()\[\]\"'“”‘’/|-]+", "", (s or "")).lower()


def verify(lang: str, raw: dict[str, Any], entries: dict[str, RegisterEntry]) -> dict[str, Any]:
    kept, dropped = [], []
    for s in raw.get("skills", []):
        ids = [i for i in s.get("evidence", []) if i in entries and entries[i].language == lang]
        problems = []
        if len(ids) < 2:
            problems.append(f"only {len(ids)} valid evidence ids (cited {s.get('evidence')})")
        ex = _norm(s.get("example_spoken", ""))
        if ex and ids and not any(ex in _norm(entries[i].colloquial + entries[i].code_mixed) or
                                  any(tok and tok in _norm(entries[i].colloquial + entries[i].code_mixed)
                                      for tok in [_norm(x) for x in re.split(r"[\s/;,]+", s.get("example_spoken", "")) if len(x) > 3])
                                  for i in ids):
            problems.append("spoken example does not occur in the cited evidence")
        rec = {**s, "evidence": ids, "verified_evidence": [
            {"id": i, "domain": entries[i].source_domain, "formal": entries[i].formal_phrase[:140],
             "said": entries[i].colloquial[:140]} for i in ids[:3]]}
        (dropped if problems else kept).append({**rec, "problems": problems} if problems else rec)
    return {"language": lang, "scope": "agent speech only (native-annotator corrections of LLM agent turns)",
            "source": "registries/linguistic/colloquial_register.jsonl (9 service domains, no automotive)",
            "status": "evidence-verified, NOT native-reviewed", "skills": kept, "dropped_on_verification": dropped,
            "cannot_learn_from_this_corpus": raw.get("cannot_learn_from_this_corpus", []),
            "data_quality_notes": raw.get("data_quality_notes", [])}


@lru_cache(maxsize=16)
def load_skills(lang: str) -> dict[str, Any]:
    f = SKILL_DIR / f"{lang}.yaml"
    return yaml.safe_load(f.read_text(encoding="utf-8")) if f.exists() else {}


def render(lang: str, max_skills: int | None = None) -> str:
    """Compact prompt block: principle + one real formal->spoken pair per skill. ALL verified skills by default
    (2026-11-18: a top-10 cut dropped e.g. ML-S18 openings); communicative functions first, then by confidence."""
    d = load_skills(lang)
    if not d.get("skills"):
        return "(no verified skills for this language yet)"
    order = {"high": 0, "medium": 1, "low": 2}
    sk = sorted(d["skills"], key=lambda s: (s.get("area") != "function", order.get(s.get("confidence"), 3)))[:max_skills]
    lines = []
    for s in sk:
        ev = (s.get("verified_evidence") or [{}])[0]
        pair = f" e.g. «{ev.get('formal', '')[:60]}» → «{ev.get('said', '')[:60]}»" if ev else ""
        txt = re.sub(r"\s*\((?:[^()]*\d[^()]*)\)", "", s["principle"])      # drop count parentheses
        first = re.split(r"(?<=\.)\s+(?=[A-Z])|\s*(?:Counts?|Evidence counts?):", txt, maxsplit=1)[0].strip()[:260]
        lines.append(f"- {first}{pair}")
    return "\n".join(lines)


def build_all(responses: dict[str, dict[str, Any]]) -> dict[str, Any]:
    entries = {e.entry_id: e for e in load(CORPUS)}
    SKILL_DIR.mkdir(parents=True, exist_ok=True)
    summary = {}
    for lang, raw in responses.items():
        v = verify(lang, raw, entries)
        (SKILL_DIR / f"{lang}.yaml").write_text(yaml.safe_dump(v, allow_unicode=True, sort_keys=False, width=140), encoding="utf-8")
        summary[lang] = {"kept": len(v["skills"]), "dropped": len(v["dropped_on_verification"])}
    load_skills.cache_clear()
    return summary
