"""Executable business registry compiled from catalog.yaml + scenario archetypes + tools.yaml."""
from __future__ import annotations

from functools import lru_cache
from typing import Any

import yaml

from zen.paths import PROMPTS

DOM = PROMPTS.parent / "registries" / "domains"


@lru_cache(maxsize=4)
def compile_registry(domain: str = "automotive") -> dict[str, Any]:
    from zen.registries.domain import load_scenarios, load_tools
    cat = yaml.safe_load((DOM / domain / "catalog.yaml").read_text(encoding="utf-8"))
    tools = load_tools(domain); arch = load_scenarios(domain)
    trans = {(t["from_scenario"], t["to_scenario"]): t for t in cat["transitions"]}
    comps = {c["id"]: c for c in cat["composites"]}
    cat_sc = {s["id"]: {**s, "use_case": u["id"]} for u in cat["use_cases"] for s in u["scenarios"]}
    exe, problems = {}, []
    for sid, sd in arch.items():
        comp = comps.get(sd.composite) if sd.composite else None
        seq = sd.catalog_scenarios
        steps = [{"from": a, "to": b, "in_catalog": (a, b) in trans, "reason": trans.get((a, b), {}).get("reason")} for a, b in zip(seq, seq[1:])]
        missing_tools = [t for t in sd.tools if t not in tools]
        if missing_tools:
            problems.append(f"{sid}: tools not implemented {missing_tools}")
        exe[sid] = {"id": sid, "title": sd.title, "direction": sd.direction, "use_cases": sd.use_cases, "composite": sd.composite,
                    "composite_flow": comp["flow"] if comp else None, "catalog_scenarios": seq, "transitions": steps,
                    "transitions_valid": all(s["in_catalog"] for s in steps), "tools": sd.tools, "outcomes": sd.terminal_states,
                    "policies": [p.id for p in sd.policies], "world_variants": [v["id"] for v in sd.world_variants],
                    "customer_reasons": len(sd.customer_reasons), "opportunity_hints": sd.opportunity_hints,
                    "business_purpose": sd.business_purpose}
    covered = {c for e in exe.values() for c in e["catalog_scenarios"]}
    not_exec = {k: v for k, v in cat_sc.items() if k not in covered}
    return {"domain": domain, "catalog_version": cat.get("version"), "executable": exe, "catalog_scenarios": len(cat_sc),
            "catalog_not_executable": sorted(not_exec), "composites": len(comps), "transitions": len(trans), "problems": problems}
