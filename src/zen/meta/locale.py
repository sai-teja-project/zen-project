"""meta-locale/1: locale packs. hi-IN and ta-IN are COMPILED by code from registries that already exist (reuse first); fields no
registry holds stay empty with source "to author (Phase 1 locale_phrasing layer)" and are filled only by the authoring scripts.
te/mr/kn/ml/bn/en-IN are schema stubs. Nothing here is reviewed by a native speaker.

Also: the locale consistency check (names, cities, registration state, dealer, no cross-locale leftovers) used by the compiler.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import yaml

from zen.meta.schemas import City, LocalePack

VERSION = "meta-locale/1"
REPO = Path(__file__).resolve().parents[3]
TO_AUTHOR = "to author (Phase 1 locale_phrasing layer)"
STUBS = ["te-IN", "mr-IN", "kn-IN", "ml-IN", "bn-IN", "en-IN"]
_GLOSS = [("day after tomorrow", 2), ("day before yesterday", -2), ("tomorrow", 1), ("yesterday", -1)]
_DAYPART = {"evening": [17, 20], "afternoon": [12, 16], "morning": [8, 11], "night": [20, 23]}


def _offsets(gloss: str) -> list[int]:
    g = gloss.lower(); out = []
    for k, v in _GLOSS:
        if k in g: out.append(v); g = g.replace(k, "")
    return out


def build_pack(locale: str, repo: Path = REPO) -> LocalePack:
    if locale in STUBS: return LocalePack(locale=locale, status="stub")
    lang = yaml.safe_load((repo / f"registries/languages/{locale}.yaml").read_text())
    stt = (yaml.safe_load((repo / "registries/linguistic/stt_confusions_v2.yaml").read_text())["languages"]).get(locale, {})
    from zen.simulation import persona as P
    rel, parts = {}, {}
    for w, gloss in (lang.get("temporal_expressions") or {}).items():
        o = _offsets(gloss)
        if o: rel[w] = o
        for k, v in _DAYPART.items():
            if k in gloss.lower(): parts[w] = v
    rd = lang.get("region_defaults") or {}
    cities = [City(name=rd["city"], state={"UP": "Uttar Pradesh", "TN": "Tamil Nadu"}.get(rd["reg_prefix"][:2], ""), reg_prefix=rd["reg_prefix"],
                   dealers=[rd["dealer"]])] if rd.get("city") else []
    if locale in P.POOLS:
        names: dict[str, list[str]] = {}
        for g, full in P.POOLS[locale]["NAMES"]: names.setdefault(g, []).append(full.split(" ")[0])
        surn = sorted({full.split(" ", 1)[1] for _, full in P.POOLS[locale]["NAMES"] if " " in full})
    else:
        names = {g: list(P.FIRST[g]) + list(P.MORE_FIRST.get(g, [])) for g in ("male", "female")}; surn = list(P.LAST)
    lo, hi = (lang.get("script_unicode_ranges") or [[0, 0]])[0]
    pol = (lang.get("script_policy") or {}).get("default", "")
    from zen.meta.script_convention import registry as _sc
    nl = ((_sc().get(locale) or {}).get("nativised_loanwords") or {})
    pack = LocalePack(
        nativised_loanwords_proposed=list(nl.get("proposed") or []), nativised_loanwords=list(nl.get("approved") or []),
        locale=locale, status="draft", script=lang.get("script", ""), script_ranges=[(lo, hi)],
        stt_script_modes=["native", "roman", "mixed"],      # owner fix 4a: production has all three (hi automotive 61% romanised); "roman" = romanised
        honorifics=[re.sub(r"\s*\(.*\)", "", x) for x in lang.get("politeness_forms") or []],
        first_person_gendered={"hi-IN": True, "ta-IN": False}.get(locale),
        number_grouping="lakh_crore", relative_days=rel, dayparts=parts,
        weekday_names=list(lang.get("weekday_names") or []),
        stt_confusions=[tuple(map(str, p)) for p in (stt.get("digit_pairs") or []) + (stt.get("word_pairs") or [])],
        first_names=names, surnames=surn, cities=cities,
        retained_english=list(lang.get("automotive_terms_retained_in_english") or []),
        sources={"script/ranges/honorifics/weekdays/retained_english/relative_days/dayparts": f"registries/languages/{locale}.yaml",
                 "stt_confusions": "registries/linguistic/stt_confusions_v2.yaml (calibrated_from_real_stt: false)",
                 "first_names/surnames": "src/zen/simulation/persona.py pools (fictional)",
                 "cities": f"registries/languages/{locale}.yaml region_defaults (1 city); more cities with reg prefixes: {TO_AUTHOR}",
                 "fractions": TO_AUTHOR, "gender_forms": TO_AUTHOR, "colloquial": f"{TO_AUTHOR}, sliced from registries/linguistic/colloquial_sanitized.jsonl",
                 "retained_by_use_case": TO_AUTHOR})
    return pack


def merge_authored(pack: LocalePack, authored: dict[str, Any]) -> LocalePack:
    """add authored locale_phrasing fields (validated output of an authoring run); never overwrites a compiled field silently."""
    d = pack.model_dump()
    for k, v in authored.items():
        if k in ("locale", "status", "native_review", "prov", "_prov"): continue
        if k == "cities": d["cities"] = d["cities"] + [c for c in v if c["name"] not in {x["name"] for x in d["cities"]}]
        elif isinstance(v, dict) and isinstance(d.get(k), dict): d[k] = {**v, **d[k]}
        elif not d.get(k): d[k] = v
        d["sources"][k] = authored.get("_source", "authored")
    d["sources"].pop("_source", None); d.pop("_source", None)
    return LocalePack.model_validate({k: v for k, v in d.items() if k != "_source"})


def save_packs(out: Path = REPO / "registries/meta/locale") -> list[Path]:
    out.mkdir(parents=True, exist_ok=True); paths = []
    for loc in ["hi-IN", "ta-IN"] + STUBS:
        p = out / f"{loc}.json"; p.write_text(json.dumps(build_pack(loc).model_dump(), ensure_ascii=False, indent=1)); paths.append(p)
    return paths


# ---- consistency ---------------------------------------------------------------------------------------------------------------------
def _strings(x: Any) -> list[str]:
    if isinstance(x, str): return [x]
    if isinstance(x, dict): return [s for v in x.values() for s in _strings(v)]
    if isinstance(x, list): return [s for v in x for s in _strings(v)]
    return []


def consistency_problems(views: dict[str, Any], pack: LocalePack, others: list[LocalePack], binding: dict[str, Any]) -> list[str]:
    """binding: {city, reg_prefix, dealer, names:[...]} chosen for this call. Fails on a city/dealer/name from another locale
    (GOLD-T5 007: a Barabanki address in a Tamil call), a registration prefix that does not match the city, or names outside the pack."""
    out = []; mine = {c.name: c for c in pack.cities}
    c = mine.get(binding.get("city"))
    if not c: out.append(f"city {binding.get('city')!r} is not in the {pack.locale} pack")
    else:
        if binding.get("reg_prefix") != c.reg_prefix: out.append(f"registration prefix {binding.get('reg_prefix')} does not match {c.name} ({c.reg_prefix})")
        if c.dealers and binding.get("dealer") not in c.dealers: out.append(f"dealer {binding.get('dealer')!r} not listed for {c.name}")
    pool = {n for ns in pack.first_names.values() for n in ns}
    for n in binding.get("names") or []:
        if n.split(" ")[0] not in pool: out.append(f"name {n!r} not in the {pack.locale} pack")
    own = {x.lower() for x in [cc.name for cc in pack.cities] + [d for cc in pack.cities for d in cc.dealers] + list(pool)}
    foreign = {}
    for o in others:
        if o.locale == pack.locale: continue
        for cc in o.cities:
            foreign[cc.name.lower()] = f"{o.locale} city"; foreign.update({d.lower(): f"{o.locale} dealer" for d in cc.dealers})
            foreign[cc.reg_prefix.lower()] = f"{o.locale} registration prefix"
        for ns in o.first_names.values(): foreign.update({n.lower(): f"{o.locale} name" for n in ns})
    from zen.simulation import persona as P
    for a in P.AREA:                                         # the legacy Hindi-belt area list (source of the GOLD-T5 007 leftover)
        for part in re.split(r",\s*|a village near\s+", a):
            if part.strip() and part.strip().lower() not in own and pack.locale != "hi-IN": foreign.setdefault(part.strip().lower(), "hi-IN legacy area")
    text = " " + " ".join(_strings({k: v for k, v in views.items() if k != "ground_truth"})).lower() + " "
    for w, kind in foreign.items():
        if w in own: continue
        if re.search(rf"(?<![\w]){re.escape(w)}(?![\w])", text): out.append(f"cross-locale leftover: {kind} {w!r}")
    return sorted(set(out))
