"""stt-profile/1 (owner fix 4, 2026-12-01; amendment A7). Replaces "one STT script mode per call" and the amendment-10 per-turn draws.

4a CALLER STT SCRIPT = A DEPLOYMENT PROPERTY. Each deployment has one profile per locale: native | romanised | mixed, assigned across
   the approved deployments in proportion to production (registries/linguistic/production_aggregates/stt_script_profile_v1.json):
   hi-IN from automotive Hindi calls (measured); ta-IN from Tamil all-domain calls (REF-2 fallback: 4 automotive calls; domain-sensitive);
   other locales borrowed from hi-IN and tagged. Fixed, deterministic rules per profile (no random per-turn draw):
   - romanised: every turn in Latin (native words romanised); IDs/registrations Latin; numbers digits; English Latin.
   - native: native words in native script; English loanwords stay as the author wrote them (production native turns are 99.8% native
     letters, so English terms are usually transliterated); IDs/registrations Latin; numbers digits.
   - mixed: reproduces the measured drivers of switching inside production mixed calls, by content and the previous turn:
     an English sentence or an ID/number-only turn -> Latin; a short turn (<= 2 words) right after a Latin turn -> Latin (persistence);
     every other turn -> native. Production also has romanised Hindi turns that no content cue explains (17-30%); this rule does not
     draw them at random (owner: no random per-turn draws), and the realised share is reported against production.
4b AGENT OUTPUT SCRIPT (owner final rule, 2026-12-01; every agent turn, every locale): native-language words in native script, English
   words in Latin; en-IN all Latin. A02.S03 per turn: a native word in Latin = FAIL; an English word transliterated into native script
   = FAIL unless on the locale's APPROVED nativised-loanword list (registries/meta/script_convention.yaml); a whole reply of >= 4 Latin
   words with no native script = FAIL. IDs, registrations and amounts follow the TTS formatting policy (not scored here).
   LIMITATION: transliterations are recognised only if listed in registries/linguistic/l2_loanword_map.yaml (exact word match).
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

VERSION = "stt-profile/1"
REPO = Path(__file__).resolve().parents[3]
AGG = REPO / "registries/linguistic/production_aggregates/stt_script_profile_v1.json"
PROFILES = ("romanised", "mixed", "native")
DEPLOYMENTS = ["DEP-FINANCE", "DEP-INSURANCE", "DEP-OEM-CARE", "DEP-RSA", "DEP-SALES", "DEP-SERVICE"]   # owner-approved 2026-12-01
# legacy (pre-M-META) plans carry an archetype, not a deployment: archetype -> deployment (DEPLOYMENT_PROPOSAL.md grouping)
ARCHETYPE_DEPLOYMENT = {"AUT-ARCH-SALES-EMI": "DEP-SALES", "AUT-ARCH-BOOKING-CANCEL": "DEP-SALES", "AUT-ARCH-DELIVERY-BLOCKED": "DEP-SALES",
                        "AUT-ARCH-ESTIMATE": "DEP-SERVICE", "AUT-ARCH-RESCHEDULE": "DEP-SERVICE", "AUT-ARCH-BILL-DISPUTE": "DEP-SERVICE",
                        "AUT-ARCH-COMPLAINT-REOPEN": "DEP-SERVICE", "AUT-ARCH-RSA-EXPIRED": "DEP-RSA", "AUT-ARCH-RSA": "DEP-RSA"}
NAT = {"hi-IN": (0x0900, 0x097F), "mr-IN": (0x0900, 0x097F), "ta-IN": (0x0B80, 0x0BFF), "te-IN": (0x0C00, 0x0C7F), "kn-IN": (0x0C80, 0x0CFF),
       "ml-IN": (0x0D00, 0x0D7F), "bn-IN": (0x0980, 0x09FF)}
EN_FUNC = set("the is are was to of and for please my your can will what when this that have has with not you i ok okay yes no sir madam thank thanks".split())
ID_RX = re.compile(r"[A-Za-z]{0,4}-?\d[\dA-Za-z-]*[.,]?")


# ---- 4a: profiles per deployment -----------------------------------------------------------------------------------------------------
@lru_cache(maxsize=1)
def measured() -> dict:
    return json.loads(AGG.read_text())["results"] if AGG.exists() else {}


def shares(locale: str) -> tuple[dict[str, float], dict[str, Any]]:
    """profile shares for a locale and their evidence tag."""
    m = measured(); lang = locale.split("-")[0]
    if lang == "hi" and m.get("automotive/hi"):
        src, tag = m["automotive/hi"], {"evidence": "measured", "slice": "automotive/hi", "n_calls": m["automotive/hi"]["calls_with_3plus_lettered_caller_turns"]}
    elif lang == "ta" and m.get("all/ta"):
        src, tag = m["all/ta"], {"evidence": "borrowed_from_ta_all_domains", "slice": "all/ta", "domain_sensitive": True,
                                 "n_calls": m["all/ta"]["calls_with_3plus_lettered_caller_turns"], "why": "4 automotive ta calls (REF-2 fallback)"}
    else:
        src, tag = m.get("automotive/hi") or {"call_convention": {"romanised": 1}}, {"evidence": "borrowed_from_hi_automotive", "slice": "automotive/hi"}
    c = src["call_convention"]; tot = sum(c.values()) or 1
    return {p: c.get(p, 0) / tot for p in PROFILES}, tag


def assign(locale: str, deployments: list[str] = DEPLOYMENTS) -> dict[str, str]:
    """largest-remainder apportionment of profiles over deployments (sorted ids, majority profile first). Deterministic."""
    sh, _ = shares(locale); n = len(deployments)
    quota = {p: sh[p] * n for p in PROFILES}; seats = {p: int(quota[p]) for p in PROFILES}
    for p in sorted(PROFILES, key=lambda p: -(quota[p] - seats[p]))[: n - sum(seats.values())]: seats[p] += 1
    order = [p for p in sorted(PROFILES, key=lambda p: -sh[p]) for _ in range(seats[p])]
    return dict(zip(sorted(deployments), order))


def profile_for_plan(plan: dict, locale: str) -> str:
    dep = (plan or {}).get("deployment_id") or ARCHETYPE_DEPLOYMENT.get((plan or {}).get("archetype") or "", "DEP-SERVICE")
    return assign(locale).get(dep, "romanised")


# ---- 4a: the deterministic per-turn rule --------------------------------------------------------------------------------------------
def turn_kind(text: str) -> str:
    words = (text or "").split(); low = [re.sub(r"[^\w]", "", w.lower()) for w in words]
    if not words: return "empty"
    if sum(w in EN_FUNC for w in low) >= 2 or all(w in EN_FUNC for w in low if w): return "english_sentence"
    if all(ID_RX.fullmatch(w) for w in words): return "id_or_number"
    return "short" if len(words) <= 2 else "other"


def target_script(text: str, profile: str, prev_latin: bool) -> str:
    """'latin' or 'native' for this caller turn under the profile (deterministic)."""
    if profile == "romanised": return "latin"
    k = turn_kind(text)
    if k in ("english_sentence", "id_or_number"): return "latin"
    if profile == "mixed" and k == "short" and prev_latin: return "latin"
    return "native"


def apply(text: str, language: str, profile: str, state: dict) -> str:
    """recognised caller text in the profile's script; state carries prev_latin across the call's turns."""
    from zen.simulation.romanise import romanise
    tgt = target_script(text, profile, bool(state.get("prev_latin")))
    out = romanise(text, language) if tgt == "latin" else text
    state["prev_latin"] = tgt == "latin"; state.setdefault("labels", []).append(tgt)
    return out


# ---- consistency checker (KATs; a gate for future runs) ------------------------------------------------------------------------------
def infer_profile(feats: list[dict]) -> str:
    lab = [f for f in feats if f.get("label") not in ("no_letters", None)]
    if lab and all(f["native_tokens"] == 0 for f in lab): return "romanised"
    return "mixed"


def caller_violations(feats: list[dict], profile: str | None = None) -> list[dict]:
    """feats: per caller turn {label, native_tokens, latin_tokens, english_sentence, id_or_number_only, words}. A turn whose script does
    not follow the profile's deterministic rule is a violation (a 'random flip'). profile None -> inferred (legacy calls)."""
    prof = profile or infer_profile(feats); out = []; prev_latin = False
    for i, f in enumerate(feats):
        if f.get("label") in ("no_letters", None): continue
        is_latin = f["native_tokens"] == 0
        kind = "english_sentence" if f.get("english_sentence") else "id_or_number" if f.get("id_or_number_only") else "short" if f.get("words", 3) <= 2 else "other"
        if prof == "romanised": want_latin = True
        elif kind in ("english_sentence", "id_or_number"): want_latin = None          # Latin expected, native tolerated (agent cannot know)
        elif prof == "mixed" and kind == "short" and prev_latin: want_latin = True
        else: want_latin = False
        if want_latin is True and not is_latin: out.append({"turn": i + 1, "kind": kind, "got": "native", "want": "latin", "profile": prof})
        if want_latin is False and is_latin: out.append({"turn": i + 1, "kind": kind, "got": "latin", "want": "native", "profile": prof})
        prev_latin = is_latin
    return out


# ---- 4b: agent output script, per turn (A02.S03) -------------------------------------------------------------------------------------
@lru_cache(maxsize=8)
def _registry(language: str) -> dict:
    p = REPO / f"registries/languages/{language}.yaml"
    d = yaml.safe_load(p.read_text()) if p.exists() else {}
    lm = yaml.safe_load((REPO / "registries/linguistic/l2_loanword_map.yaml").read_text()).get("map", {}).get(language, {})
    dt = yaml.safe_load((REPO / "registries/linguistic/english_domain_terms.yaml").read_text())["terms"]   # rare English business words
    return {"markers": {m.lower() for m in d.get("romanized_markers") or []}, "domain_english": {t.lower() for t in dt},
            "english": {t.lower() for t in d.get("automotive_terms_retained_in_english") or []}, "loan_native": set(lm)}


def _is_english(w: str, reg: dict) -> bool:
    if w in reg["english"] or w in EN_FUNC or w in reg["domain_english"]: return True
    try:
        from wordfreq import zipf_frequency
        return zipf_frequency(w, "en") >= 3.0
    except ImportError:                                  # without the lexicon only the markers decide
        return w not in reg["markers"]


def agent_turn_script(text: str, language: str, nativised: set[str] | None = None) -> dict:
    """{native_in_latin, english_in_latin, english_transliterated (unlisted: fails), nativised (listed: fine), verdict}."""
    from zen.meta.script_convention import approved_loanwords
    words = (text or "").split()
    base = {"native_in_latin": [], "english_in_latin": 0, "english_transliterated": [], "nativised": [], "whole_reply_latin": False}
    if language == "en-IN":                              # en-IN: all Latin
        native_words = [w for w in words if any(lo <= ord(ch) <= hi for lo, hi in NAT.values() for ch in w)]
        return {**base, "english_in_latin": len(words) - len(native_words), "native_script_in_english_call": native_words,
                "verdict": "fail" if native_words else "pass"}
    if language not in NAT: return {**base, "verdict": "pass"}
    reg = _registry(language); lo, hi = NAT[language]; nil, eil, etr, listed = [], 0, [], []
    allowed = approved_loanwords(language) if nativised is None else nativised
    for w in words:
        core = re.sub(r"^[^\w\u0900-\u0DFF]+|[^\w\u0900-\u0DFF]+$", "", w)
        if not core: continue
        if any(lo <= ord(ch) <= hi for ch in core):
            if core in allowed: listed.append(core)
            elif core in reg["loan_native"]: etr.append(core)
            continue
        if not re.search(r"[A-Za-z]", core) or ID_RX.fullmatch(core) or core[:1].isupper() and core.lower() not in reg["markers"]:
            continue                                     # digits, IDs, proper names (capitalised) are not scored
        low = core.lower()
        if low in reg["markers"] or not _is_english(low, reg): nil.append(low)
        else: eil += 1
    native = sum(1 for ch in (text or "") if lo <= ord(ch) <= hi)
    whole_latin = native == 0 and eil + len(nil) >= 4    # a Roman-script reply in a vernacular call (GOLD-T5 011)
    fail = bool(nil) or bool(etr) or whole_latin
    return {**base, "native_in_latin": nil, "english_in_latin": eil, "english_transliterated": etr, "nativised": listed,
            "whole_reply_latin": whole_latin, "verdict": "fail" if fail else "pass"}


def agent_turn_features(text: str, language: str) -> dict:
    """counts only (for KAT fixtures without text)."""
    r = agent_turn_script(text, language)
    return {"native_in_latin": len(r["native_in_latin"]), "english_in_latin": r["english_in_latin"], "whole_reply_latin": r.get("whole_reply_latin", False),
            "english_transliterated": len(r["english_transliterated"]), "verdict": r["verdict"]}
