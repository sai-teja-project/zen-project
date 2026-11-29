"""Scenario-to-sub-axis opportunity map with per-sub-axis opportunity contracts.

Contract = authoritative definition + conditions (rubric triggers/applicability) + scope + compatible scenarios +
diagnostic levers (structural target conditions, faults) + status (supported / unsupported / no_rubric).
Compatibility prior per (scenario, sub-axis): realised discovery history if any, else scenario hints, else weak.
Intended opportunities come from here; coverage is only ever awarded from verified discovery."""
from __future__ import annotations

import collections
import glob
import json
from functools import lru_cache
from typing import Any

import yaml

from zen.paths import PROMPTS

ROOT = PROMPTS.parent

# diagnostic levers already implemented (targets.SPEC + fault plans); variants are generation guidance only
LEVERS = {"A04.S01": ["A04.S01.V07", "A04.S01.V02", "A04.S01.V01", "A04.S01.V04"], "A06.S02": ["A06.S02.V01"],
          "A06.S01": ["A06.S01.V01"], "A04.S03": ["A04.S03.V01"], "A07.S03": ["A07.S03.V01"], "A07.S06": ["A07.S06.V06"],
          "A08.S02": ["A08.S02.V01"], "A03.S05": ["A03.S05.V04"], "A05.S05": ["A05.S05.V04"]}


@lru_cache(maxsize=1)
def history() -> dict[tuple[str, str], int]:
    """Realised (verified) opportunities per (scenario, sub-axis) across existing discovery records."""
    c = collections.Counter()
    for f in glob.glob(str(ROOT / "data" / "experiments" / "discovery" / "*.json")):
        try:
            for x in json.load(open(f)):
                for v in x.get("verified", []):
                    c[(x["scenario"], v["sub_axis_id"])] += 1
        except Exception:
            pass
    return dict(c)


def faults(domain: str) -> dict:
    from zen.domains import load
    return load(domain).faults()


@lru_cache(maxsize=8)
def opportunity_map(domain: str = "automotive") -> dict[str, Any]:
    from zen.engine.registry import compile_registry
    from zen.registries.taxonomy import load_taxonomy
    rub = yaml.safe_load((ROOT / "registries/evaluation/subaxis_rubrics/active_draft.yaml").read_text())["rubrics"]
    uns = yaml.safe_load((ROOT / "registries/evaluation/subaxis_rubrics/unsupported.yaml").read_text())["rubrics"]
    reg = compile_registry(domain); h = history(); out = {}; FAULTS = faults(domain)
    for a in load_taxonomy().axes:
        for s in a.sub_axes:
            r = rub.get(s.id, {})
            status = "unsupported" if s.id in uns else ("supported" if s.id in rub else "no_rubric")
            compat = {}
            for sid, e in reg["executable"].items():
                hist = h.get((sid, s.id), 0)
                hinted = any(v.startswith(s.id + ".") for v in e["opportunity_hints"])
                compat[sid] = {"realised_before": hist, "hinted": hinted,
                               "prior": (hist + 1) / (hist + 3) if hist else (0.3 if hinted else 0.05)}
            out[s.id] = {"axis": a.id, "name": s.name, "definition": (s.definition or "")[:400], "status": status,
                         "conditions": (r.get("triggers") or []) + (r.get("applicability") or []),
                         "scope": r.get("evaluation_scope") or [], "unsupported_reason": uns.get(s.id, {}).get("unsupported_reason"),
                         "variants_as_guidance": [v.name for v in s.variants], "diagnostic_levers": LEVERS.get(s.id, []),
                         "faults": FAULTS.get(s.id, {}), "compatible": compat}
    return out
