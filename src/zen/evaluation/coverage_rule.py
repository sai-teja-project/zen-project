"""coverage-rule/2 (owner decision 2026-11-25). A sub-axis is COVERED only with >= 10 qualified items from >= 5 distinct source
calls and >= 2 distinct personas or language registers. Generation targets 12-13 items and stops for a sub-axis once it reaches
TARGET. Untrusted rows are excluded before counting. One rule for freeze, generation stop and reports."""
from __future__ import annotations

from collections import defaultdict
from typing import Any, Iterable

VERSION = "coverage-rule/2"
MIN_ITEMS, MIN_CALLS, MIN_VARIETY, TARGET = 10, 5, 2, 12


def status(items: Iterable[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """items: {sub_axis, call, persona, register}. Returns per sub-axis counts and covered / partial / reached_target."""
    g: dict[str, dict[str, Any]] = defaultdict(lambda: {"items": 0, "calls": set(), "personas": set(), "registers": set()})
    for it in items:
        s = g[it["sub_axis"]]; s["items"] += 1; s["calls"].add(it["call"])
        if it.get("persona"): s["personas"].add(it["persona"])
        if it.get("register"): s["registers"].add(it["register"])
    out = {}
    for sa, s in sorted(g.items()):
        variety = max(len(s["personas"]), len(s["registers"]))
        why = [w for w, bad in (("items", s["items"] < MIN_ITEMS), ("calls", len(s["calls"]) < MIN_CALLS), ("variety", variety < MIN_VARIETY)) if bad]
        out[sa] = {"items": s["items"], "calls": len(s["calls"]), "personas": len(s["personas"]), "registers": len(s["registers"]),
                   "covered": not why, "short_of": why, "reached_target": s["items"] >= TARGET}
    return out
