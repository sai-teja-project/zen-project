"""Catalogue utilisation audit (catalog-audit/1, 2026-11-22). For every supplied catalogue scenario, composite and
transition: is it LOADED (the engine reads it), EXECUTABLE (an archetype or grounded package can realise it with signed
sandbox evidence), and USED (realised situations / generated calls reference it)? Each non-executable item gets its
precise blocker. Deterministic; no model calls. Writes registries/domains/<d>/catalog_utilisation.json.
Usage: python scripts/catalog_audit.py [domain]"""
import glob, json, sys
from collections import Counter
from pathlib import Path

import yaml

from zen.registries.domain import domain_dir, load_catalog, load_scenarios, load_tools

D = sys.argv[1] if len(sys.argv) > 1 else "automotive"
dd = domain_dir(D); cat = load_catalog(D); arch = load_scenarios(D); tools = load_tools(D)
rules = yaml.safe_load((dd / "realization.yaml").read_text())["scenarios"]
hand = {a: s for a, s in arch.items() if not s.grounding}
grd = {a: s for a, s in arch.items() if s.grounding}
grd_exec = {}
for a in grd:
    try:
        from zen.domain.grounding import check_executable
        r = check_executable(D, a); grd_exec[a] = r
    except Exception as e:  # noqa: BLE001
        grd_exec[a] = {"executable": False, "error": f"{type(e).__name__}: {e}"[:200], "evidence_runs": []}
exec_pkgs = {**{a: "hand_written_archetype" for a in hand}, **{a: "grounded_composition" for a, r in grd_exec.items() if r.get("executable")}}

# usage: situations (approved) and generated calls per archetype / catalogue scenario
sit_use, call_use = Counter(), Counter()
for f in (dd / "situations").glob("*.yaml"):
    s = yaml.safe_load(f.read_text())
    if s.get("status") == "approved":
        sit_use[s["archetype"]] += 1
for f in glob.glob(str(Path.home() / "zen_experiments/screening-*/S*__C__a*.json")):
    try:
        r = json.loads(Path(f).read_text())
    except Exception:  # noqa: BLE001
        continue
    if (r.get("trace") or {}).get("events"):
        call_use[(r["trace"].get("scenario_id"))] += 1

scen = {}
for u in cat.use_cases:
    for sc in u.scenarios:
        pk = sorted(a for a in exec_pkgs if sc.id in arch[a].catalog_scenarios)
        blocked = sorted(a for a, r in grd_exec.items() if not r.get("executable") and sc.id in arch[a].catalog_scenarios)
        if pk:
            status, blocker = "executable", None
        elif sc.id in rules and blocked:
            runs = [x for a in blocked for x in grd_exec[a].get("evidence_runs", []) if not x.get("ok")]
            status, blocker = "state_blocked", "; ".join(sorted({f"{x['tool']}: {str(x['error'])[:120]}" for x in runs})) or "grounding failed"
        elif sc.id in rules:
            status, blocker = "rule_but_not_grounded", "evidence rule exists; no composition containing it was grounded"
        else:
            status, blocker = "no_capability", "no tool in the registry realises this scenario (tool + sandbox state + evidence rule needed)"
        scen[sc.id] = {"name": sc.name, "use_case": u.id, "direction": sc.direction, "status": status, "packages": pk,
                       "blocker": blocker, "situations": sum(sit_use[a] for a in pk), "calls": sum(call_use[a] for a in pk)}
comp = {}
for c in cat.composites:
    pk = sorted(a for a in exec_pkgs if arch[a].composite == c.id)
    miss = [s for s in c.scenarios if scen[s]["status"] == "no_capability"]
    stb = [s for s in c.scenarios if scen[s]["status"] in ("state_blocked", "rule_but_not_grounded")]
    g = [a for a in grd if arch[a].composite == c.id]
    if pk:
        st, bl = "executable", None
    elif g:
        st, bl = "grounded_not_executable", "; ".join(f"{x['tool']}: {str(x['error'])[:100]}" for a in g for x in grd_exec[a].get("evidence_runs", []) if not x.get("ok"))
    elif miss:
        st, bl = "missing_capability", f"scenarios without any realising tool: {miss}"
    elif stb:
        st, bl = "state_blocked", f"scenarios blocked by state/grounding: {stb}"
    else:
        st, bl = "groundable_not_grounded", "all scenarios have evidence rules; not yet grounded"
    comp[c.id] = {"flow": c.flow, "direction": c.direction, "scenarios": c.scenarios, "status": st, "packages": pk, "blocker": bl,
                  "situations": sum(sit_use[a] for a in pk), "calls": sum(call_use[a] for a in pk)}
ex_s = {s for s, v in scen.items() if v["status"] == "executable"}
trans = [{"from": t.from_scenario, "to": t.to_scenario, "reason": t.reason, "executable": t.from_scenario in ex_s and t.to_scenario in ex_s,
          "in_executable_package": any([t.from_scenario, t.to_scenario] == arch[a].catalog_scenarios[i:i + 2]
                                       for a in exec_pkgs for i in range(len(arch[a].catalog_scenarios) - 1))}
         for t in cat.transitions]
summary = {"scenarios": {"total": len(scen), **Counter(v["status"] for v in scen.values())},
           "composites": {"total": len(comp), **Counter(v["status"] for v in comp.values())},
           "transitions": {"total": len(trans), "both_ends_executable": sum(t["executable"] for t in trans),
                           "inside_an_executable_package": sum(t["in_executable_package"] for t in trans)},
           "packages": {"hand_written": len(hand), "grounded_executable": sum(1 for r in grd_exec.values() if r.get("executable")),
                        "grounded_blocked": sum(1 for r in grd_exec.values() if not r.get("executable"))},
           "missing_tools_unlock": {}}
out = {"version": "catalog-audit/1", "domain": D, "summary": summary, "scenarios": scen, "composites": comp, "transitions": trans,
       "grounded_packages": {a: {"composite": arch[a].composite, "executable": r.get("executable"),
                                 "evidence_runs": r.get("evidence_runs")} for a, r in grd_exec.items()}}
(dd / "catalog_utilisation.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str))
print(json.dumps(summary, indent=1))
