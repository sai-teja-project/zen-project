"""Logical composition contracts for business archetypes (2026-11-19).

A composition states how catalogue scenarios relate within ONE call:
  required      all must be realised for a full composition (conjunction)
  optional      may be realised; never a deficit
  conditional   [{scenario, when}] required only when the condition holds (documented, not auto-evaluated)
  alternatives  [[...], [...]] exactly one branch is expected per call; across calls each branch is an outcome to cover
  sequence      [[a, b]] a before b when both occur
  terminal_outcomes  legitimate end states
Without an explicit contract the archetype is treated as the legacy implicit conjunction of catalog_scenarios in order,
and every report says so (semantics UNCONFIRMED). The engine never rewrites a composition: detected conflicts are
reported for the domain team and the infeasible part is excluded from allocation."""
from __future__ import annotations

from typing import Any


def contract(sd) -> dict[str, Any]:
    c = sd.composition
    if c:
        return {"required": list(c.get("required", [])), "optional": list(c.get("optional", [])),
                "conditional": list(c.get("conditional", [])), "alternatives": [list(b) for b in c.get("alternatives", [])],
                "sequence": [list(x) for x in c.get("sequence", [])], "terminal_outcomes": list(c.get("terminal_outcomes", sd.terminal_states)),
                "semantics": "explicit", "provenance": c.get("provenance", "unspecified")}
    cs = list(sd.catalog_scenarios)
    return {"required": cs, "optional": [], "conditional": [], "alternatives": [], "sequence": [[a, b] for a, b in zip(cs, cs[1:])],
            "terminal_outcomes": list(sd.terminal_states), "semantics": "implicit_conjunction (UNCONFIRMED)", "provenance": "legacy default"}


def _vals(rule: dict, k: str) -> set:
    v = (rule.get("args") or {}).get(k)
    return set(v if isinstance(v, list) else [v]) if v is not None else set()


def conflicts(domain: str, sd) -> list[dict[str, Any]]:
    """Requirements that cannot all hold in one call, detected from realisation rules and tool semantics:
      mutually_exclusive_single_action: two required scenarios are realised only by the SAME mutating tool with
        DISJOINT values of one argument, where the archetype's policies or the tool forbid a second such action in a
        call (idempotent single dispatch). Typical sign of alternative branches written as a conjunction.
      no_realisation_rule: a required scenario has no rule / its tools are not available in the archetype.
      sequence_not_in_catalogue: a required ordering is not a catalogue transition (warning only)."""
    import yaml
    from zen.evaluation.business_path import _catalog
    from zen.registries.domain import domain_dir, load_tools
    rules = yaml.safe_load((domain_dir(domain) / "realization.yaml").read_text()).get("scenarios", {})
    tools = load_tools(domain); c = contract(sd); out = []
    req = c["required"]
    for s in req:
        rs = rules.get(s, [])
        if not rs or not {r["tool"] for r in rs} <= set(sd.tools):
            out.append({"kind": "no_realisation_rule", "scenarios": [s], "severity": "infeasible"})
    single = "never create two" in " ".join(p.text.lower() for p in sd.policies) or any("idempotency_key" in (tools[t].json_schema().get("parameters", {}).get("properties", {})) for t in sd.tools if t in tools)
    for i, a in enumerate(req):
        for b in req[i + 1:]:
            for ra in rules.get(a, []):
                for rb in rules.get(b, []):
                    if ra["tool"] != rb["tool"] or not getattr(tools.get(ra["tool"]), "mutating", False):
                        continue
                    keys = set(ra.get("args") or {}) & set(rb.get("args") or {})
                    dis = [k for k in keys if _vals(ra, k) and _vals(rb, k) and not (_vals(ra, k) & _vals(rb, k))]
                    if dis and single:
                        out.append({"kind": "mutually_exclusive_single_action", "scenarios": [a, b], "tool": ra["tool"],
                                    "argument": dis[0], "values": [sorted(_vals(ra, dis[0])), sorted(_vals(rb, dis[0]))],
                                    "severity": "infeasible",
                                    "note": "both required in one call, but realised only by different values of one single-commit action; "
                                            "possibly alternative branches -- domain team to confirm (engine does not redefine)"})
    trans, _ = _catalog(domain)
    for a, b in c["sequence"]:
        if (a, b) not in trans:
            out.append({"kind": "sequence_not_in_catalogue", "scenarios": [a, b], "severity": "warning"})
    return out


def feasibility_report(domain: str, scenario_ids: list[str]) -> dict[str, Any]:
    from zen.registries.domain import load_scenarios
    arch = load_scenarios(domain)
    return {s: {"semantics": contract(arch[s])["semantics"], "conflicts": conflicts(domain, arch[s]),
                "full_composition_feasible": not any(x["severity"] == "infeasible" for x in conflicts(domain, arch[s]))}
            for s in scenario_ids}
