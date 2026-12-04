"""Shared, role-aware colloquial guidance service (2026-11-19). Used identically by every generation method.

Knowledge layers (originals untouched; layer assignment is an overlay with its own provenance):
  shared    language-wide spoken-language principles (morphology, sentence construction, code-mixing, written-vs-spoken,
            everyday vocabulary, transitions). Evidence is agent-side corrections; applying them to customers is a
            HYPOTHESIS and is labelled so.
  agent     professional agent register and communicative functions (register, function, pragmatics).
  domain    domain-specific language: domain_variation skills + the domain package's retained English terms.
  customer  customer-side behaviour principles from registries/knowledge/conversation_behaviour.yaml, each with its own
            provenance tag. No empirical customer speech corpus exists yet.

Boundaries: `for_agent` accepts only what a deployed agent can observe; `for_customer` only what the customer can
observe plus its own speech profile. Neither accepts the other side's private data, and guidance shapes EXPRESSION
only: it never contains a next action, decision or outcome.

Retrieval validation: same language; native-script languages reject alternatives with no native-script characters;
speaker role must match (the corpus is agent-only, so customers receive no corpus examples); rows with structural
issues or identifier-like strings (phone, email, card, Aadhaar, PAN, UPI) are excluded and counted.

Every call returns a GuidanceRecord: layer, skill ids, example ids, selection reasons, the exact sanitized text and its
sha256. Copy detection (`distinctive_copies`) flags verbatim reuse of distinctive example n-grams in generated speech,
ignoring n-grams that recur across many corpus entries (ordinary expressions)."""
from __future__ import annotations

import hashlib
import re
from collections import Counter
from dataclasses import asdict, dataclass, field
from functools import lru_cache
from typing import Any

import yaml

from zen.paths import PROMPTS

REG = PROMPTS.parent / "registries"
LAYERS_FILE = REG / "linguistic" / "skill_layers.yaml"
GUIDANCE_VERSION = "guidance/1"
NATIVE_SCRIPT = {"hi-IN": r"[ऀ-ॿ]", "mr-IN": r"[ऀ-ॿ]", "ta-IN": r"[஀-௿]",
                 "te-IN": r"[ఀ-౿]", "kn-IN": r"[ಀ-೿]", "ml-IN": r"[ഀ-ൿ]"}
PII = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+|(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)|(?<!\d)\d{4}\s\d{4}\s\d{4}(?!\d)"
                 r"|(?<!\d)(?:\d[ -]?){13,16}(?!\d)|\b[A-Z]{5}\d{4}[A-Z]\b")
HARD_ISSUES = ("confidence_column_shift", "multi_phrase_row", "alternative_identical_to_formal", "alternative_fully_latin")
AREA_LAYER = {"morphology": "shared", "sentence": "shared", "written_vs_spoken": "shared", "code_mixing": "shared",
              "terminology": "shared", "transition": "shared", "register": "agent", "function": "agent",
              "pragmatics": "agent", "domain_variation": "domain"}
CUSTOMER_GROUPS = ("customer_behaviour", "how_people_talk", "language", "turn_taking", "emotion")


@dataclass
class GuidanceRecord:
    version: str
    role: str
    language: str
    domain: str
    function: str
    skill_ids: list[str] = field(default_factory=list)
    example_ids: list[str] = field(default_factory=list)
    principle_ids: list[str] = field(default_factory=list)
    reasons: list[str] = field(default_factory=list)
    excluded: dict[str, int] = field(default_factory=dict)
    text: str = ""
    sha256: str = ""

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


@lru_cache(maxsize=1)
def layers() -> dict[str, dict[str, str]]:
    """skill id -> {layer, rationale, provenance}; explicit overlay entries override the area rule."""
    from zen.linguistics.skills import load_skills
    doc = yaml.safe_load(LAYERS_FILE.read_text()) if LAYERS_FILE.exists() else {}
    over = (doc or {}).get("overrides", {})
    out = {}
    for lang in NATIVE_SCRIPT:
        for s in load_skills(lang).get("skills", []):
            lay = AREA_LAYER.get(s.get("area"), "agent")
            out[s["id"]] = over.get(s["id"]) or {"layer": lay, "rationale": f"area={s.get('area')}",
                                                "provenance": "engine rule by skill area (not native-reviewed)"}
    return out


def _skills(lang: str, wanted: set[str]) -> list[dict]:
    from zen.linguistics.skills import load_skills
    rank = {"high": 0, "medium": 1, "low": 2}
    sk = [s for s in load_skills(lang).get("skills", []) if layers()[s["id"]]["layer"] in wanted]
    return sorted(sk, key=lambda s: rank.get(s.get("confidence"), 3))


def valid_example(e, lang: str, role: str, allow_full_english: bool = False) -> str | None:
    """None if usable, else the exclusion reason. allow_full_english keeps a fully-English spoken alternative (legitimate
    code-switching, Latin script per the script policy); such entries carry the issue tag full_english_switch."""
    if e.language != lang:
        return "language"
    if (e.speaker_role or "agent") != role:
        return "speaker_role"
    if any(i in (e.issues or []) for i in HARD_ISSUES):
        return "structural_issue"
    full_en = "full_english_switch" in (e.issues or []) or (allow_full_english and re.fullmatch(r"[\x00-\x7F\s]+", e.colloquial or ""))
    if lang in NATIVE_SCRIPT and not re.search(NATIVE_SCRIPT[lang], e.colloquial or "") and not full_en:
        return "script"
    if any(PII.search(x or "") for x in (e.formal_phrase, e.colloquial, e.code_mixed, e.reason)):
        return "identifier_like_string"
    return None


def function_for_agent(visible_history: list[dict[str, Any]]) -> str:
    """Communicative function of the agent's next move, from OBSERVABLE history only (deterministic cues)."""
    if not visible_history:
        return "greeting_self_intro"
    last = visible_history[-1]
    txt = str(last.get("content") or "")
    if last.get("role") == "tool":
        return "money_amount" if re.search(r"\d{3,}", txt) else "process_steps"
    if re.search(r"\d", txt):
        return "confirm_verify"
    return "request_info" if len(visible_history) < 6 else "explain_policy"


SANITIZED = REG / "linguistic" / "colloquial_sanitized.jsonl"
SANITIZED_MANIFEST = REG / "linguistic" / "colloquial_sanitized.manifest.json"


def resource_status() -> dict[str, Any]:
    """Which colloquial resource may feed prompts. Default: ONLY the sanitized resource, and only once its manifest
    says approved (ZEN_ALLOW_PENDING_SANITIZED=1 permits a pending resource for OFFLINE mock tests only)."""
    import json, os
    if not SANITIZED.exists() or not SANITIZED_MANIFEST.exists():
        return {"usable": False, "why": "sanitized resource missing"}
    m = json.loads(SANITIZED_MANIFEST.read_text())
    ok = m.get("approval", {}).get("status") == "approved" or os.environ.get("ZEN_ALLOW_PENDING_SANITIZED") == "1"
    sha = hashlib.sha256(SANITIZED.read_bytes()).hexdigest()
    if sha != m.get("sha256"):
        return {"usable": False, "why": "sanitized resource changed since its manifest"}
    return {"usable": ok, "why": "approved" if m.get("approval", {}).get("status") == "approved" else "pending approval", "sha256": sha}


def _load_sanitized():
    import json
    from zen.linguistics.colloquial import RegisterEntry
    out = []
    for l in SANITIZED.read_text(encoding="utf-8").splitlines():
        if l.strip():
            d = json.loads(l)
            out.append(RegisterEntry(entry_id=d["entry_id"], language=d["language"], source_domain=d["source_domain"], source_workbook="",
                                     source_sheet="", source_row=0, agent_sentence="", formal_phrase=d["formal_phrase"], meaning="",
                                     colloquial=d["colloquial"], code_mixed=d.get("code_mixed", ""), reason="", reason_category=d["reason_category"],
                                     confidence=d["confidence"], functions=d["functions"], issues=d.get("issues", []),
                                     speaker_role=d.get("speaker_role", "agent")))
    return out


def _examples(lang: str, role: str, function: str, domain_hint: str | None, k: int, seed: int, excluded: Counter):
    st = resource_status()
    if not st["usable"]:
        excluded["resource_not_usable: " + st["why"]] += 1
        return []
    if "sanitized" not in _CORPUS_CACHE:
        _CORPUS_CACHE["sanitized"] = _load_sanitized()
    pool = []
    for e in _CORPUS_CACHE["sanitized"]:
        why = valid_example(e, lang, role)
        if why:
            excluded[why] += 1 if e.language == lang else 0
            continue
        pool.append(e)
    rank = {"high": 0, "medium": 1, "low": 2}
    key = lambda e: (function not in e.functions, rank.get(e.confidence.lower(), 3),
                     int(hashlib.sha1(f"{seed}|{e.entry_id}".encode()).hexdigest()[:8], 16))
    picked, dom, fn = [], Counter(), Counter()
    whole = function == "whole_call"                   # single-author: spread across all communicative functions
    for e in sorted(pool, key=key):
        if len(picked) >= k:
            break
        f0 = (e.functions or ["general"])[0]
        if dom[e.source_domain] >= (max(2, k // 4) if whole else 2) or (whole and fn[f0] >= 3):
            continue
        picked.append(e); dom[e.source_domain] += 1; fn[f0] += 1
    return picked


_CORPUS_CACHE: dict[str, list] = {}


def _corpus(path: str, load):
    if path not in _CORPUS_CACHE:
        from pathlib import Path
        _CORPUS_CACHE[path] = load(Path(path))
    return _CORPUS_CACHE[path]


def _finish(rec: GuidanceRecord, lines: list[str]) -> GuidanceRecord:
    rec.text = "\n".join(lines)
    rec.sha256 = hashlib.sha256(rec.text.encode()).hexdigest()
    return rec


def _cut(s: str, n: int) -> str:
    """profile zen-v3-gold-c1 only: cut at a word boundary (correctness-1: no prompt line may end mid-word); every other profile keeps the legacy s[:n]."""
    try:
        from zen.engine import correctness1 as C1
        if C1.prompts_active(): return C1.clip(s, n)
    except Exception:
        pass
    return s[:n]


def for_agent(language: str, domain: str, visible_history: list[dict[str, Any]], *, english_terms: list[str] | None = None,
              k: int = 6, seed: int = 0, whole_call: bool = False) -> GuidanceRecord:
    """Agent-side expression guidance. Inputs: language, domain, the agent's OBSERVABLE history (rendered messages).
    whole_call=True (single author, who writes every turn at once): ~4x examples spread across all functions, so the
    example exposure is comparable to what per-turn participants receive over a call."""
    fn = "whole_call" if whole_call else function_for_agent(visible_history)
    k = k * 4 if whole_call else k
    rec = GuidanceRecord(GUIDANCE_VERSION, "agent", language, domain, fn)
    lines = [f"How a native {language} agent sounds on the phone (expression only; your decisions are yours):"]
    for s in _skills(language, {"shared", "agent", "domain"}):
        rec.skill_ids.append(s["id"]); rec.reasons.append(f"{s['id']}: layer {layers()[s['id']]['layer']}, confidence {s.get('confidence')}")
        lines.append(f"- {_cut(s['principle'].split('. ')[0], 240)}")
    exc: Counter = Counter()
    ex = _examples(language, "agent", fn, domain, k, seed, exc)
    rec.excluded = dict(exc)
    if ex:
        lines.append(f"Contrasting pairs from other service domains (illustrate the principle; never copy them):")
        for e in ex:
            rec.example_ids.append(e.entry_id); rec.reasons.append(f"{e.entry_id}: function {fn if fn in e.functions else 'other'}, {e.source_domain}")
            tag = " (whole phrase switched to English)" if "full_english_switch" in (e.issues or []) else ""
            lines.append(f"- «{_cut(e.formal_phrase, 80)}» → «{_cut(e.colloquial, 80)}»{tag}")
    if english_terms:
        lines.append("Domain words normally kept in English: " + ", ".join(english_terms[:30]))
    return _finish(rec, lines)


def for_customer(language: str, domain: str, delivered_history: list[dict[str, Any]], speech_profile: dict[str, Any],
                 *, english_terms: list[str] | None = None) -> GuidanceRecord:
    """Customer-side expression guidance. Inputs: language, domain, what the customer actually HEARD, and the
    customer's own speech profile. No agent instructions, records or tool results."""
    from zen.generation.knowledge import TAG, load as load_behaviour
    rec = GuidanceRecord(GUIDANCE_VERSION, "customer", language, domain, "customer_turn")
    lines = [f"How ordinary {language} callers talk (expression only; what you want and decide comes from your own situation):"]
    for g in CUSTOMER_GROUPS:
        for p in load_behaviour()["principles"].get(g, []):
            rec.principle_ids.append(p["id"]); rec.reasons.append(f"{p['id']}: group {g}, provenance {p['provenance']}")
            lines.append(f"- {p['text']} [{TAG.get(p['provenance'], p['provenance'])}]")
    shared = _skills(language, {"shared"})
    if shared:
        lines.append("Spoken-language principles of this language (learned from agent corrections; whether they hold for "
                     "callers is a hypothesis, use them only where natural):")
        for s in shared:
            rec.skill_ids.append(s["id"]); rec.reasons.append(f"{s['id']}: shared layer applied to customer (hypothesis)")
            lines.append(f"- {_cut(s['principle'].split('. ')[0], 240)}")
    if speech_profile:
        lines.append("Your own way of speaking: " + "; ".join(f"{k}: {v}" for k, v in speech_profile.items()))
    if english_terms:
        lines.append("Everyday English words people use for these things: " + ", ".join(english_terms[:20]))
    rec.excluded = {"corpus_examples": 1}            # corpus has no customer turns: none supplied, by design
    return _finish(rec, lines)


def _tok(s: str) -> list[str]:
    return re.findall(r"\w+", (s or "").lower())


@lru_cache(maxsize=8)
def _ngram_df(lang: str, n: int = 4) -> Counter:
    from zen.linguistics.colloquial import load
    from zen.linguistics.skills import CORPUS
    df: Counter = Counter()
    for e in _corpus(str(CORPUS), load):
        if e.language == lang:
            t = _tok(e.colloquial)
            df.update({tuple(t[i:i + n]) for i in range(len(t) - n + 1)})
    return df


def distinctive_copies(language: str, generated_text: str, example_ids: list[str], n: int = 4, common_df: int = 3) -> list[dict]:
    """Verbatim reuse of DISTINCTIVE example n-grams (appearing in < common_df corpus entries) in generated speech."""
    from zen.linguistics.colloquial import load
    from zen.linguistics.skills import CORPUS
    if "sanitized" not in _CORPUS_CACHE and SANITIZED.exists():
        _CORPUS_CACHE["sanitized"] = _load_sanitized()
    pool = _CORPUS_CACHE.get("sanitized") or _corpus(str(CORPUS), load)     # examples come from the sanitized resource
    ex = {e.entry_id: e for e in pool if e.entry_id in set(example_ids)}
    gen = _tok(generated_text); g = {tuple(gen[i:i + n]) for i in range(len(gen) - n + 1)}
    df = _ngram_df(language, n); out = []
    for i, e in ex.items():
        t = _tok(e.colloquial)
        for ng in {tuple(t[j:j + n]) for j in range(len(t) - n + 1)}:
            if ng in g and df[ng] < common_df:
                out.append({"example_id": i, "ngram": " ".join(ng), "corpus_df": df[ng]})
    return out
