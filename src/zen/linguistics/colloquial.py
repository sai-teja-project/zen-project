"""Colloquial register resource built from the native-annotator workbooks.

Source: `*_scenario_intent_annotator_workbook*.xlsx` — native speakers ran customer-service role-plays with an LLM
agent and recorded, per agent sentence, the formal/bookish/odd phrase, its meaning, what people normally say, an
optional code-mixed form, the reason and a confidence. These are **agent-register corrections** (not customer speech,
not automotive). Annotator names (the "Notes" column) and conversation IDs are dropped at ingest.

Provider-independent: plain JSONL + a deterministic retrieval function. Nothing here calls a model.
"""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Iterable

LANG_NAMES = {"hindi": "hi-IN", "kannada": "kn-IN", "malayalam": "ml-IN", "marathi": "mr-IN", "tamil": "ta-IN",
              "telugu": "te-IN", "gujarati": "gu-IN", "bengali": "bn-IN"}
HEADER_KEYS = {  # header prefix (lower) -> field
    "experiment": "experiment", "language": "language", "conversation id": "conversation_id",
    "exact agent sentence": "agent_sentence", "formal / bookish": "formal_phrase", "simple meaning": "meaning",
    "what normal people say": "colloquial", "common english": "code_mixed", "why did it sound odd": "reason",
    "confidence": "confidence",
}
# Coarse reason categories, derived from the free-text "why" column (heuristic; reported, never used as truth).
REASON_PATTERNS = [
    ("too_formal", r"too formal|formal"), ("bookish_literary", r"bookish|literary|written|document"),
    ("scripted", r"script|robotic|template|call.?cent"), ("closing_formula", r"closing|good day|ending|शुभ"),
    ("politeness_overuse", r"please|ದಯವಿಟ್ಟು|कृपया|repeated|honorific"), ("translationese", r"translat|literal|unnatural"),
    ("wrong_word", r"wrong|incorrect|odd|strange|not used"),
]
# Communicative functions (heuristic keyword map over the English meaning + reason) used for retrieval.
FUNCTION_PATTERNS = [
    ("greeting_self_intro", r"\b(speaking|talking|my name|calling from|hello|i am)\b"),
    ("closing", r"\b(good day|anything else|further help|thank|hope .*helpful)\b"),
    ("request_info", r"\b(tell me|share|provide|could you|can you|would you|let me know|enter|fill)\b"),
    ("confirm_verify", r"\b(confirm|verify|verification|registered|check)\b"),
    ("explain_policy", r"\b(charge|fee|policy|premium|cover|minimum|maintain|eligible|interest|terms)\b"),
    ("apology_empathy", r"\b(sorry|apolog|inconvenience|understand)\b"),
    ("time_schedule", r"\b(time|date|schedule|slot|appointment|days?|hours?|tomorrow)\b"),
    ("money_amount", r"\b(amount|payment|pay|refund|balance|rupee|cost|price)\b"),
    ("process_steps", r"\b(process|step|procedure|submit|apply|application|document)\b"),
]


@dataclass
class RegisterEntry:
    entry_id: str
    language: str
    source_domain: str
    source_workbook: str
    source_sheet: str
    source_row: int
    agent_sentence: str
    formal_phrase: str
    meaning: str
    colloquial: str
    code_mixed: str
    reason: str
    reason_category: str
    confidence: str
    functions: list[str] = field(default_factory=list)
    speaker_role: str = "agent"
    validation: str = "single_native_annotator_unreviewed"
    issues: list[str] = field(default_factory=list)


def _norm(s: Any) -> str:
    if s is None:
        return ""
    s = unicodedata.normalize("NFC", str(s)).replace("‌", "‌").strip()
    return re.sub(r"\s+", " ", s)


def _lang(s: str) -> str | None:
    s = s.strip().lower()
    for k, v in LANG_NAMES.items():
        if s.startswith(k[:4]):
            return v
    return None


def _cat(reason: str) -> str:
    r = reason.lower()
    for name, pat in REASON_PATTERNS:
        if re.search(pat, r):
            return name
    return "other" if r else "unspecified"


def _functions(e: dict[str, str]) -> list[str]:
    text = f"{e['meaning']} {e['code_mixed']} {e['reason']}".lower()
    return [n for n, p in FUNCTION_PATTERNS if re.search(p, text)] or ["general"]


def _header_map(row: tuple) -> dict[int, str] | None:
    cells = [_norm(c).lower() for c in row]
    if not any(c.startswith("exact agent sentence") for c in cells):
        return None
    m = {}
    for i, c in enumerate(cells):
        for k, f in HEADER_KEYS.items():
            if c.startswith(k):
                m[i] = f
    return m


def ingest_workbooks(paths: Iterable[Path]) -> tuple[list[RegisterEntry], dict[str, Any]]:
    import openpyxl

    out: list[RegisterEntry] = []
    stats: dict[str, Any] = {"rows_seen": 0, "dropped": Counter(), "per_workbook": {}}
    seen: dict[tuple, str] = {}
    for p in sorted(paths):
        domain = p.name.split("_scenario_intent")[0]
        wb = openpyxl.load_workbook(p, read_only=True, data_only=True)
        kept = 0
        for ws in wb.worksheets[1:]:
            hmap = None
            carry = {"experiment": "", "language": ""}
            for ri, row in enumerate(ws.iter_rows(values_only=True), start=1):
                if not row or not any(c is not None for c in row):
                    continue
                h = _header_map(row)
                if h:
                    hmap = h
                    continue
                if not hmap:
                    continue
                rec = {f: _norm(row[i]) if i < len(row) else "" for i, f in hmap.items()}
                for k in ("experiment", "language"):
                    if rec.get(k):
                        carry[k] = rec[k]
                    rec[k] = carry[k]
                stats["rows_seen"] += 1
                rec.setdefault("code_mixed", "")
                rec.setdefault("confidence", "")
                lang = _lang(rec.get("language", ""))
                if not rec.get("formal_phrase") or not rec.get("colloquial"):
                    stats["dropped"]["missing_phrase_or_alternative"] += 1
                    continue
                if not lang:
                    stats["dropped"]["unknown_language"] += 1
                    continue
                issues = []
                if rec["colloquial"] == rec["formal_phrase"]:
                    issues.append("alternative_identical_to_formal")
                if rec.get("meaning") and rec["meaning"] == rec["colloquial"]:
                    issues.append("meaning_column_equals_alternative")
                conf = rec.get("confidence", "").strip().lower()
                if not conf or conf in {"—", "-"}:
                    issues.append("no_confidence")
                elif conf not in _CONF_RANK:
                    issues.append("confidence_column_shift")
                    rec["confidence"] = ""
                if not re.search(r"[\u0900-\u0DFF]", rec["colloquial"]):
                    issues.append("alternative_fully_latin")
                if len(rec["formal_phrase"]) > 80 or ";" in rec["formal_phrase"] or re.match(r"^\s*1\.", rec["formal_phrase"]):
                    issues.append("multi_phrase_row")
                key = (lang, rec["formal_phrase"].lower(), rec["colloquial"].lower())
                if key in seen:
                    stats["dropped"]["duplicate"] += 1
                    continue
                eid = "COL-" + hashlib.sha1("|".join(key).encode()).hexdigest()[:10]
                seen[key] = eid
                e = RegisterEntry(
                    entry_id=eid, language=lang, source_domain=domain, source_workbook=p.name,
                    source_sheet=ws.title, source_row=ri, agent_sentence=rec.get("agent_sentence", ""),
                    formal_phrase=rec["formal_phrase"], meaning=rec.get("meaning", ""), colloquial=rec["colloquial"],
                    code_mixed=rec.get("code_mixed", ""), reason=rec.get("reason", ""),
                    reason_category=_cat(rec.get("reason", "")), confidence=rec.get("confidence", ""),
                    issues=issues)
                e.functions = _functions(asdict(e))
                out.append(e)
                kept += 1
        stats["per_workbook"][p.name] = kept
    stats["dropped"] = dict(stats["dropped"])
    stats["entries"] = len(out)
    stats["by_language"] = dict(Counter(e.language for e in out))
    stats["by_domain"] = dict(Counter(e.source_domain for e in out))
    stats["by_reason_category"] = dict(Counter(e.reason_category for e in out))
    stats["by_confidence"] = dict(Counter(e.confidence or "(none)" for e in out))
    stats["with_issues"] = sum(bool(e.issues) for e in out)
    return out, stats


def save(entries: list[RegisterEntry], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(asdict(e), ensure_ascii=False) for e in entries) + "\n")


def load(path: Path) -> list[RegisterEntry]:
    if not path.exists():
        return []
    return [RegisterEntry(**json.loads(l)) for l in path.read_text().splitlines() if l.strip()]


# Automotive call functions -> which communicative functions are most relevant.
CONTEXT_FUNCTIONS = {
    "outbound_opening": ["greeting_self_intro", "time_schedule"],
    "scheduling": ["time_schedule", "confirm_verify", "request_info"],
    "estimate_approval": ["money_amount", "explain_policy", "confirm_verify"],
    "sales_finance": ["money_amount", "explain_policy", "process_steps"],
    "roadside": ["request_info", "money_amount", "apology_empathy"],
    "complaint": ["apology_empathy", "process_steps", "confirm_verify"],
    "closing": ["closing"],
}
def scenario_contexts(scenario_id: str) -> list[str]:
    """Call-phase contexts for an archetype, from its domain package's skill map (generic fallback: closing)."""
    from zen.domains import load
    from zen.registries.domain import load_scenarios
    import pkgutil, zen.domains as D
    for m in pkgutil.iter_modules(D.__path__):
        try:
            pkg = load(m.name)
        except ValueError:
            continue
        if scenario_id in pkg.skill_map:
            return pkg.skill_map[scenario_id]
    return ["closing"]
_CONF_RANK = {"high": 0, "medium": 1, "low": 2}


def retrieve(entries: list[RegisterEntry], *, language: str, scenario_id: str, k: int = 8, seed: int = 0,
             exclude_ids: set[str] | None = None) -> list[RegisterEntry]:
    """Deterministic, context-conditioned retrieval: same language only; prefer functions relevant to the
    scenario's call phases; prefer high-confidence, issue-free entries; spread across functions and source
    domains; seed rotates choices so matched configs do not all see the same examples."""
    # privacy + validity (2026-11-19): entries with identifier-like strings or failing language/script/role checks never
    # reach a prompt (zen.linguistics.guidance.valid_example); before this fix ~0.8% of retrievals (te, kn) included one
    from zen.linguistics.guidance import valid_example
    pool = [e for e in entries if e.language == language and not (exclude_ids and e.entry_id in exclude_ids)
            and valid_example(e, language, "agent") is None]
    if not pool:
        return []
    wanted: list[str] = []
    for c in scenario_contexts(scenario_id):
        wanted += [f for f in CONTEXT_FUNCTIONS[c] if f not in wanted]

    def score(e: RegisterEntry) -> tuple:
        rel = min((wanted.index(f) for f in e.functions if f in wanted), default=len(wanted))
        h = int(hashlib.sha1(f"{seed}|{e.entry_id}".encode()).hexdigest()[:8], 16)
        hard = any(i in e.issues for i in ("confidence_column_shift", "multi_phrase_row", "alternative_identical_to_formal"))
        return (hard, _CONF_RANK.get(e.confidence.lower(), 3), rel, len(e.formal_phrase) > 40, h)

    by_fn: dict[str, list[RegisterEntry]] = defaultdict(list)
    for e in sorted(pool, key=score):
        by_fn[next((f for f in e.functions if f in wanted), "other")].append(e)
    order = wanted + ["other"]
    picked: list[RegisterEntry] = []
    used_dom: Counter = Counter()
    while len(picked) < k and any(by_fn.get(f) for f in order):
        for f in order:
            lst = by_fn.get(f)
            if lst and len(picked) < k:
                lst.sort(key=lambda e: used_dom[e.source_domain])  # stable: domain spread
                e = lst.pop(0)
                picked.append(e)
                used_dom[e.source_domain] += 1
    return picked


def render_block(picked: list[RegisterEntry]) -> str:
    if not picked:
        return "(no annotated register examples available for this language)"
    lines = []
    for e in picked:
        alt = e.colloquial + (f"  | code-mixed: {e.code_mixed}" if e.code_mixed and e.code_mixed != e.colloquial else "")
        lines.append(f"- avoid «{e.formal_phrase}» → people say «{alt}» ({e.reason_category}; from {e.source_domain})")
    return "\n".join(lines)
