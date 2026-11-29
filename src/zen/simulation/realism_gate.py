"""realism-gate/1 (FINAL PLAN A2/A5, v2). Limits against the good-call reference and the production outcome mix.

Per call (gate, reject on fail):
  agent words per turn: median <= 18, p90 <= 25 (registries/linguistic/realism_reference_goodcalls_v1.json: automotive_matched
  median 19.5 / p90 25 and overall median 17 / p90 26; the plan fixes 18 / 25). Calls with fewer than 3 agent turns use the
  per-turn maximum against the p90 limit only (a median of 1-2 turns is not a call-level statistic).
Per batch (planner allocation, not a per-call gate):
  naturalistic outcome mix close to production (call-mix/1 code-only aggregate, 358 automotive
  calls, two labellers, outcome agreement 0.846): dropped/incomplete 0.634, declined 0.120, completed 0.109,
  follow-up 0.103 (transferred / unclear 0.017 each are folded into follow-up / not planned)."""
from __future__ import annotations

import json
import re
from functools import lru_cache
from statistics import median
from typing import Any

VERSION = "realism-gate/3"   # /3: call-spec S2 as amended (per-call p90 <= 30 only; median and question rate are batch metrics)
_V2 = "realism-gate/2"   # /2: limits 20 / 26 (STOP 1 rule) + to_shorten repair targeting
MEDIAN_MAX, P90_MAX = 20, 30   # call-spec amendment 2.11 (2026-11-27): per-call gate p90 <= 30; median <= 20 is a BATCH metric   # STOP 1 rule (owner, 2026-11-26): length rejections 30% > 20% -> 20 / 26 (was 18 / 25)
OUTCOMES = ("dropped_or_incomplete", "declined_or_not_interested", "completed_in_call", "follow_up_arranged")


@lru_cache(maxsize=1)
def production_mix() -> dict[str, float]:
    from zen.paths import PROMPTS
    from zen.engine.call_mix import fields                    # call-mix/1: code-only aggregate (production_labels/ retired)
    d = fields()["outcome"]
    mix = {k: d.get(k, {"share": 0.0})["share"] for k in OUTCOMES}
    mix["follow_up_arranged"] += d.get("transferred", {}).get("share", 0)
    tot = sum(mix.values())
    return {k: v / tot for k, v in mix.items()}


def _p90(v: list[int]) -> float:
    s = sorted(v); k = 0.9 * (len(s) - 1); lo = int(k); hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (k - lo)


def words(events: list) -> list[int]:
    g = lambda e, k: e.get(k) if isinstance(e, dict) else getattr(e, k, None)
    out = []
    for e in events:
        if g(e, "type") == "agent_generated":
            t = re.sub(r"<end_call\s*/>", "", g(e, "raw_text") or "").strip()
            if t: out.append(len(t.split()))
    return out


def turn_issues(events: list) -> list[str]:
    w = words(events)
    if not w:
        return []
    if len(w) < 3:
        return [f"agent turn of {max(w)} words > p90 limit {P90_MAX}"] if max(w) > P90_MAX else []
    out = []
    if _p90(w) > P90_MAX: out.append(f"agent words per turn p90 {_p90(w):.1f} > {P90_MAX}")
    return out


def batch_measures(events_per_call: list[list]) -> dict:
    """S2 batch metrics (amendment 2.11): median words per agent turn (<= 20) and the question rate (at most one question per turn)."""
    w = [x for ev in events_per_call for x in words(ev)]
    g = lambda e, k: e.get(k) if isinstance(e, dict) else getattr(e, k, None)
    turns = [re.sub(r"<end_call\s*/>", "", g(e, "raw_text") or "") for ev in events_per_call for e in ev if g(e, "type") == "agent_generated" and (g(e, "raw_text") or "").strip()]
    multi_q = sum(1 for t in turns if t.count("?") + t.count("？") > 1)
    return {"median_words": median(w) if w else None, "median_ok": (median(w) <= MEDIAN_MAX) if w else None,
            "turns_with_more_than_one_question": multi_q, "question_rate": (sum(t.count("?") for t in turns) / len(turns)) if turns else None}


R1_TARGET = {"median": 19, "p90": 25}
# ---- goodcalls-by-language/1 (v2.5 A13 amendment, owner 2026-11-28): R1-R6 targets and the A11 length gate come from
# realism_reference_goodcalls_v1.json BY LANGUAGE (hi-IN -> hi_or_mr, ta-IN -> ta); all_calls_for_contrast kept for contrast only.
REF_LANG = {"hi-IN": "hi_or_mr", "ta-IN": "ta"}
GOOD_TOL = 0.15


def goodcalls_ref(language: str | None = None, contrast: bool = False) -> dict:
    import json as _j
    from pathlib import Path as _P
    d = _j.loads((_P(__file__).resolve().parents[3] / "registries/linguistic/realism_reference_goodcalls_v1.json").read_text())
    if contrast: return d["all_calls_for_contrast"]
    return d["by_language"].get(REF_LANG.get(language or "", ""), d["automotive_matched"])


def length_gate_p90(language: str | None) -> int:
    """A11 per-call agent-turn p90 limit: the language's good-call p90 plus the R1 tolerance (hi-IN 25.5 -> 29, ta-IN 24 -> 28)."""
    return int(round(goodcalls_ref(language)["agent_p90_words"] * (1 + GOOD_TOL)))      # owner condition 3 (2026-11-27): production agent words per turn


def to_shorten(w: list[int], target: int = 22) -> list[int]:
    """Indexes (into w) of the longest turns to shorten, longest first, until the whole call fits p90 once each flagged turn is
    brought down to `target` words. Owner condition 3 (2026-11-27): a turn already within range (<= P90_MAX) is never shortened,
    and the target is inside the production range (22), not below it (was 12)."""
    v = list(w); out: list[int] = []
    fits = lambda v: (max(v) <= P90_MAX) if len(v) < 3 else (_p90(v) <= P90_MAX)       # S2 per-call gate: p90 only (amendment 2.11)
    for i in sorted(range(len(v)), key=lambda i: -v[i]):
        if not v or fits(v): break
        if v[i] <= max(target, P90_MAX): break                                       # within range: never shortened
        v[i] = target; out.append(i)
    return out


def realised_outcome(trace: dict, tools: dict[str, Any] | None = None) -> str:
    """Deterministic outcome label from stored events (no model): a caller hang-up / line drop before an agent close ->
    dropped; a callback or transfer -> follow-up; a committed mutating call -> completed; else declined (the call closed
    without the action)."""
    ev = trace.get("events") or []
    names = [e.get("tool_name") for e in ev if e.get("type") == "tool_result"]
    if any(n in ("schedule_callback", "transfer_to_human") for n in names):
        return "follow_up_arranged"
    if trace.get("terminal_state") == "abandoned" or any(e.get("type") == "customer_state_update" and (e.get("annotations") or {}).get("hung_up") for e in ev):
        return "dropped_or_incomplete"
    closed = any(e.get("type") == "agent_generated" and ((e.get("annotations") or {}).get("end_call") or "<end_call/>" in (e.get("raw_text") or "")) for e in ev)
    if not closed:
        return "dropped_or_incomplete"
    if tools and any(tools.get(n) and tools[n].mutating for n in names):
        return "completed_in_call"
    return "declined_or_not_interested"


def mix_distance(counts: dict[str, int]) -> float:
    """Total variation distance between a batch's outcome counts and the production mix (0 = identical)."""
    n = sum(counts.values()) or 1; p = production_mix()
    return 0.5 * sum(abs(counts.get(k, 0) / n - p[k]) for k in OUTCOMES)



CALL_TURNS_WARN = 16


def call_length_warning(events: list) -> str | None:
    """Owner, 2026-11-26: about 16 turns per call unless the scenario needs more -- a WARNING, never a rejection."""
    g = lambda e, k: e.get(k) if isinstance(e, dict) else getattr(e, k, None)
    n = sum(1 for e in events if g(e, "type") in ("agent_generated", "customer_speech") and ((g(e, "raw_text") or g(e, "text") or g(e, "reference_text") or "").strip()))
    return f"call has {n} speech turns (> {CALL_TURNS_WARN})" if n > CALL_TURNS_WARN else None
