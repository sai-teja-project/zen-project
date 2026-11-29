"""Registry-level implementation matrix for a supplied domain design (deterministic; no model calls).

Tracks scenarios, compositions and transitions independently, and separates IMPORTED definitions (present in the
supplied catalogue) from EXECUTABLE ones (an archetype with tools, policies, world state and outcomes that the sandbox,
validator and generator can all use). Importing a definition never makes it executable.

Readiness levels per item:
  imported     - in the supplied catalogue only
  executable   - covered by an executable archetype whose tools all exist in the tool registry
  validatable  - executable + world variants / terminal states the validator can check
  generatable  - validatable + covered end to end in one archetype (for a composition: all its scenarios, in order)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml

from zen.paths import PROMPTS

ROOT = PROMPTS.parent
DOM = ROOT / "registries" / "domains"
NOT_DERIVED = "not derived (needs domain grounding)"


def build(domain: str = "automotive") -> dict[str, Any]:
    from zen.registries.domain import load_scenarios, load_tools
    cat = yaml.safe_load((DOM / domain / "catalog.yaml").read_text(encoding="utf-8"))
    tools = load_tools(domain); arch = load_scenarios(domain)
    sc = {s["id"]: {**s, "use_case": u["id"], "use_case_name": u["name"]} for u in cat["use_cases"] for s in u["scenarios"]}
    comps = {c["id"]: c for c in cat["composites"]}
    trans = cat["transitions"]

    def arch_ok(a) -> tuple[bool, list[str]]:
        miss = [t for t in a.tools if t not in tools]
        return not miss, miss

    by_scenario: dict[str, list[str]] = {}
    for aid, a in arch.items():
        for s in a.catalog_scenarios:
            by_scenario.setdefault(s, []).append(aid)

    s_rows = []
    for sid, s in sc.items():
        archs = by_scenario.get(sid, [])
        a = arch[archs[0]] if archs else None
        ok, miss = arch_ok(a) if a else (False, [])
        s_rows.append({
            "id": sid, "use_case": s["use_case"], "use_case_name": s["use_case_name"], "stage": s.get("stage"),
            "name": s.get("name"), "direction": s.get("direction"), "status": "imported" + (" + executable" if a and ok else ""),
            "archetypes": archs,
            "entities": (a.entities if a and getattr(a, "entities", None) else NOT_DERIVED) if a else NOT_DERIVED,
            "tools": a.tools if a else NOT_DERIVED, "policies": [p.id for p in a.policies] if a else NOT_DERIVED,
            "initial_state": "defined" if a and getattr(a, "initial_state", None) else ("archetype world" if a else NOT_DERIVED),
            "outcomes": a.terminal_states if a else NOT_DERIVED,
            "missing_dependencies": miss if a else ["tool contracts", "policies", "initial world state", "outcome classes",
                                                    "entity schema", "state transitions"],
            "execution_ready": bool(a and ok), "validation_ready": bool(a and ok and a.terminal_states),
            "generation_ready": bool(a and ok and a.terminal_states)})

    c_rows = []
    for cid, c in comps.items():
        full = [aid for aid, a in arch.items() if a.composite == cid and set(c["scenarios"]) <= set(a.catalog_scenarios)]
        partial = sorted({aid for s in c["scenarios"] for aid in by_scenario.get(s, [])})
        a = arch[full[0]] if full else None
        ok, miss = arch_ok(a) if a else (False, [])
        covered = [s for s in c["scenarios"] if by_scenario.get(s)]
        c_rows.append({
            "id": cid, "flow": c["flow"], "scenarios": c["scenarios"], "use_cases": c.get("use_cases"),
            "direction": c.get("direction"), "also_on_call": c.get("also_on_call"),
            "status": "imported" + (" + executable" if a and ok else ""), "archetype": full[0] if full else None,
            "scenario_support": f"{len(covered)}/{len(c['scenarios'])}", "archetypes_touching_scenarios": partial,
            "tools": a.tools if a else NOT_DERIVED, "policies": [p.id for p in a.policies] if a else NOT_DERIVED,
            "missing_dependencies": miss if a else ([f"scenario {s} not executable" for s in c["scenarios"] if not by_scenario.get(s)]
                                                     + ["composition contract (shared entities, state carried between scenarios)"]),
            "execution_ready": bool(a and ok), "validation_ready": bool(a and ok), "generation_ready": bool(a and ok)})

    exec_steps = {(x, y) for r in c_rows if r["execution_ready"] for x, y in zip(r["scenarios"], r["scenarios"][1:])}
    t_rows = []
    for t in trans:
        k = (t["from_scenario"], t["to_scenario"])
        both = all(by_scenario.get(s) for s in k)
        t_rows.append({"from": k[0], "to": k[1], "reason": t.get("reason"), "used_in_composite": str(t.get("used_in_composite")) == "True",
                       "status": "imported" + (" + executable" if k in exec_steps else ""),
                       "endpoints_executable": both, "execution_ready": k in exec_steps,
                       "missing_dependencies": [] if k in exec_steps else (["transition contract (state carried across)"] if both else
                                                                          [f"scenario {s} not executable" for s in k if not by_scenario.get(s)])})

    def n(rows, key="execution_ready"):
        return sum(bool(r[key]) for r in rows)
    summary = {
        "domain": domain, "catalog_version": cat.get("version"), "catalog_source": cat.get("source"),
        "catalog_source_sha256": cat.get("source_sha256"),
        "use_cases": len(cat["use_cases"]),
        "scenarios": {"imported": len(s_rows), "executable": n(s_rows), "generation_ready": n(s_rows, "generation_ready")},
        "compositions": {"imported": len(c_rows), "executable": n(c_rows), "generation_ready": n(c_rows, "generation_ready"),
                         "with_all_scenarios_partially_supported": sum(r["scenario_support"].split("/")[0] == r["scenario_support"].split("/")[1] for r in c_rows)},
        "transitions": {"imported": len(t_rows), "executable": n(t_rows), "endpoints_executable": n(t_rows, "endpoints_executable")},
        "archetypes": {aid: {"composite": a.composite, "catalog_scenarios": a.catalog_scenarios,
                             "kind": "composition" if a.composite else "standalone scenario"} for aid, a in arch.items()},
        "tools_implemented": len(tools),
        "architecture_note": "Each archetype is a self-contained workflow with its own tool list; there is no shared "
                             "capability/state layer yet, so executable coverage does not generalise beyond these archetypes.",
    }
    return {"summary": summary, "scenarios": s_rows, "compositions": c_rows, "transitions": t_rows}


def write(domain: str = "automotive", out_dir: Path | None = None) -> Path:
    m = build(domain)
    d = out_dir or (ROOT / "docs" / "engine"); d.mkdir(parents=True, exist_ok=True)
    (d / f"{domain.upper()}_IMPLEMENTATION_MATRIX.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    s = m["summary"]
    L = [f"# {domain.title()} implementation matrix (generated by `zen domain matrix`; do not edit by hand)", "",
         f"Catalogue {s['catalog_version']} from `{s['catalog_source']}` (sha256 {str(s['catalog_source_sha256'])[:16]}).", "",
         "| level | imported | executable | generation-ready |", "|---|---|---|---|",
         f"| scenarios | {s['scenarios']['imported']} | {s['scenarios']['executable']} | {s['scenarios']['generation_ready']} |",
         f"| compositions | {s['compositions']['imported']} | {s['compositions']['executable']} | {s['compositions']['generation_ready']} |",
         f"| transitions | {s['transitions']['imported']} | {s['transitions']['executable']} | - |", "",
         f"Archetypes: " + "; ".join(f"{k} ({v['kind']}{', ' + v['composite'] if v['composite'] else ''})" for k, v in s["archetypes"].items()), "",
         s["architecture_note"], "", "## Compositions", "",
         "| id | flow | scenarios supported | status | archetype | missing |", "|---|---|---|---|---|---|"]
    for r in m["compositions"]:
        L.append(f"| {r['id']} | {r['flow']} | {r['scenario_support']} | {r['status']} | {r['archetype'] or '-'} | "
                 f"{'; '.join(r['missing_dependencies'])[:160] or '-'} |")
    L += ["", "## Scenarios", "", "| id | use case | name | dir | status | archetypes | tools |", "|---|---|---|---|---|---|---|"]
    for r in m["scenarios"]:
        tools = ", ".join(r["tools"]) if isinstance(r["tools"], list) else r["tools"]
        L.append(f"| {r['id']} | {r['use_case']} | {r['name']} | {r['direction']} | {r['status']} | {', '.join(r['archetypes']) or '-'} | {tools} |")
    L += ["", "## Transitions", "", "| from | to | in composite | status | endpoints executable |", "|---|---|---|---|---|"]
    for r in m["transitions"]:
        L.append(f"| {r['from']} | {r['to']} | {r['used_in_composite']} | {r['status']} | {r['endpoints_executable']} |")
    p = d / f"{domain.upper()}_IMPLEMENTATION_MATRIX.md"; p.write_text("\n".join(L) + "\n", encoding="utf-8")
    return p


def assumptions(domain: str = "automotive", out_dir: Path | None = None) -> Path:
    """Assumption register: every executable policy, realisation rule and world fact that the supplied design does not
    state. Until the domain team confirms an item it may guide generation but must not decide scoring."""
    from zen.registries.domain import load_scenarios
    rows = []
    for aid, a in load_scenarios(domain).items():
        for p in a.policies:
            rows.append({"id": f"{aid}/{p.id}", "kind": "policy", "text": p.text, "provenance": "assumed",
                         "source": f"registries/domains/{domain}/scenarios (archetype authored during engine development)",
                         "consequential": True, "status": "awaiting domain-team confirmation"})
    rf = DOM / domain / "realization.yaml"
    if rf.exists():
        rows.append({"id": "realization.yaml", "kind": "realisation rules", "text": "scenario realised = executed tool evidence (see file)",
                     "provenance": "derived", "source": str(rf.relative_to(ROOT)), "consequential": True, "status": "awaiting confirmation"})
    d = out_dir or (ROOT / "docs" / "engine"); d.mkdir(parents=True, exist_ok=True)
    (d / f"{domain.upper()}_ASSUMPTIONS.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    L = [f"# {domain.title()} assumption register (generated; confirm or correct with the domain team)", "",
         "Nothing below was supplied by the domain design. Items may guide generation; none may decide scoring until confirmed.", "",
         "| id | kind | statement | provenance | status |", "|---|---|---|---|---|"]
    L += [f"| {r['id']} | {r['kind']} | {r['text'].replace('|', '/')} | {r['provenance']} | {r['status']} |" for r in rows]
    p = d / f"{domain.upper()}_ASSUMPTIONS.md"; p.write_text("\n".join(L) + "\n", encoding="utf-8")
    return p
