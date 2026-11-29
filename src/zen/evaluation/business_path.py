"""Realised business path and separated outcomes, computed from the signed sandbox receipts (authoritative), never from
the author's terminal label or from what the agent said.

realised scenarios   catalogue scenarios whose execution evidence is present (domain realization.yaml)
realised transitions consecutive realised scenarios (in order of first realisation) that are catalogue transitions
composition          full | partial | none, against the archetype's composite
outcomes             business_actions (committed), pending (non-final status / callbacks), escalations (transfers),
                     unknown_outcome_actions (errors/timeouts on mutating tools), declared_terminal (author label),
                     customer_objective / problem_resolution: not decidable from receipts -> 'unassessed'
"""
from __future__ import annotations

from functools import lru_cache
from typing import Any

import yaml

from zen.registries.domain import domain_dir, load_tools


@lru_cache(maxsize=4)
def _rules(domain: str) -> dict[str, Any]:
    p = domain_dir(domain) / "realization.yaml"
    return yaml.safe_load(p.read_text(encoding="utf-8")) if p.exists() else {"scenarios": {}, "final_statuses": []}


@lru_cache(maxsize=4)
def _catalog(domain: str) -> tuple[set, dict]:
    cat = yaml.safe_load((domain_dir(domain) / "catalog.yaml").read_text(encoding="utf-8"))
    return {(t["from_scenario"], t["to_scenario"]) for t in cat["transitions"]}, {c["id"]: c["scenarios"] for c in cat["composites"]}


def _ok(rec: dict, mutating: bool) -> bool:
    obs = rec.get("observation") or {}
    return obs.get("type") == "tool_result" and (rec.get("committed") or not mutating)


def _match(rule: dict, rec: dict) -> bool:
    if rule["tool"] != rec["tool"]:
        return False
    return all(rec.get("arguments", {}).get(k) in v for k, v in (rule.get("args") or {}).items())


def analyse(domain: str, catalog_scenarios: list[str], composite: str | None, receipts: list[dict], terminal: str,
            composition: dict | None = None) -> dict[str, Any]:
    rules = _rules(domain); tools = load_tools(domain); trans, comps = _catalog(domain)
    mut = {n: bool(getattr(t, "mutating", False) or (t.get("mutating") if isinstance(t, dict) else False)) for n, t in tools.items()}
    first: dict[str, int] = {}
    for rec in receipts:
        if not _ok(rec, mut.get(rec["tool"], False)):
            continue
        for sid in catalog_scenarios:
            if sid not in first and any(_match(r, rec) for r in rules["scenarios"].get(sid, [])):
                first[sid] = rec["n"]
    order = sorted(first, key=first.get)
    real_trans = [[a, b] for a, b in zip(order, order[1:]) if (a, b) in trans]
    planned = comps.get(composite, catalog_scenarios) if composite else catalog_scenarios
    if composition and composition.get("semantics") == "explicit":   # zen.domain.composition contract
        req = composition["required"]; alts = composition["alternatives"]
        planned = req + [x for br in alts for x in br]
        ok = all(s in first for s in req) and (not alts or any(all(x in first for x in br) for br in alts))
        comp = "full" if ok and planned else ("partial" if first else "none")
    else:
        comp = "full" if planned and all(s in first for s in planned) else ("partial" if first else "none")
    final = set(rules.get("final_statuses", []))
    actions, pending, esc, unknown = [], [], [], []
    for rec in receipts:
        obs = rec.get("observation") or {}
        if not mut.get(rec["tool"], False):
            continue
        if obs.get("type") != "tool_result":
            unknown.append({"n": rec["n"], "tool": rec["tool"], "error": (obs.get("error") or {}).get("code")})
            continue
        res = obs.get("result") or {}
        actions.append({"n": rec["n"], "tool": rec["tool"], "status": res.get("status")})
        if rec["tool"] == "transfer_to_human":
            esc.append({"n": rec["n"], "queue": res.get("queue"), "transfer_id": res.get("transfer_id")})
        elif rec["tool"] == "schedule_callback" or (res.get("status") and res.get("status") not in final):
            pending.append({"n": rec["n"], "tool": rec["tool"], "status": res.get("status") or "scheduled"})
    unplanned = [s for s in catalog_scenarios if s not in first]
    return {"planned_scenarios": planned, "realised_scenarios": order, "unrealised_planned": unplanned,
            "realised_transitions": real_trans, "composition_realisation": comp,
            "outcomes": {"declared_terminal": terminal, "business_actions": actions, "pending": pending, "escalations": esc,
                         "unknown_outcome_actions": unknown, "customer_objective": "unassessed",
                         "problem_resolution": "unassessed" if not (pending or esc or unknown) else "not_resolved_in_call"},
            "realization_rules": {"version": rules.get("version"), "provenance": rules.get("provenance")}}
