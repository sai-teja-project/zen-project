"""Reconcile Zen Automotive Domain Metadata v2 with the LIVE engine (metadata-v2-adapter/1, 2026-11-22). No model calls.
Inputs: the read-only package (metadata_proposals/automotive_v2), live catalogue, realization rules (active / pending /
evidence strength), tool registry, capability bindings (registries/domains/automotive/metadata_v2/bindings.yaml), packages
(hand-written + grounded) and their executability proof. Output: RECONCILIATION.json with, per scenario, composition and
transition, the class:
  runnable_event         an executable package realises it with an ACTIVE event-strength rule
  runnable_lookup_only   executable, but the live evidence is a generic lookup that does not prove the business event
  pending_approval       its rule awaits the owner's approval (inactive)
  missing_capability     v2 capabilities with no live tool binding (named)
  missing_fixture        bound and ruled, but no executable package/state can host it
  policy_gate            v2 requires a business-policy/authority decision before execution (named)
  linked_session         v2 path spans sessions; Method C runs one session
Nothing is marked executable from metadata alone. Usage: python scripts/metadata_v2_reconcile.py"""
import hashlib, json
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[1]
PKG = REPO / "metadata_proposals/automotive_v2"
OUT = REPO / "registries/domains/automotive/metadata_v2/RECONCILIATION.json"


def main():
    from zen.domain.grounding import check_executable
    from zen.registries.domain import domain_dir, load_catalog, load_scenarios, load_tools
    man = yaml.safe_load((PKG / "MANIFEST.yaml").read_text())
    sha_ok = {f: hashlib.sha256((PKG / f).read_bytes()).hexdigest() == h for f, h in man["files_sha256"].items() if (PKG / f).exists()}
    V2S = {s["id"]: s for s in yaml.safe_load((PKG / "catalog/scenarios.yaml").read_text())["scenarios"]}
    V2C = {c["id"]: c for c in yaml.safe_load((PKG / "catalog/compositions.yaml").read_text())["active_compositions"]}
    V2T = {t["id"]: t for t in yaml.safe_load((PKG / "catalog/transitions.yaml").read_text())["transitions"]}
    binds = yaml.safe_load((REPO / "registries/domains/automotive/metadata_v2/bindings.yaml").read_text())["bindings"]
    rz = yaml.safe_load((domain_dir("automotive") / "realization.yaml").read_text())
    active, pending = rz["scenarios"], rz.get("pending_approval") or {}
    lookup_only = set((rz.get("evidence_strength") or {}).get("lookup_only") or [])
    tools = load_tools("automotive"); arch = load_scenarios("automotive"); cat = load_catalog("automotive")
    live_ids = {s.id for u in cat.use_cases for s in u.scenarios}
    # executable packages (hand-written archetypes are executable by construction; grounded need the proof, and none may
    # depend on a pending rule)
    pk_ok = {}
    for a, sd in arch.items():
        if set(sd.catalog_scenarios) & set(pending):
            pk_ok[a] = (False, f"needs pending rule(s) {sorted(set(sd.catalog_scenarios) & set(pending))}"); continue
        if sd.grounding:
            try:
                ex = check_executable("automotive", a)
                pk_ok[a] = (ex["executable"], "grounded, executability proof " + ("passed" if ex["executable"] else "failed"))
            except Exception as e:  # noqa: BLE001
                pk_ok[a] = (False, f"grounded, proof error {type(e).__name__}")
        else:
            pk_ok[a] = (True, "hand-written archetype")
    scen = {}
    for sid, s in V2S.items():
        caps = s["execution_contract"]["semantic_capabilities"]
        unbound = [c for c in caps if not binds.get(c)]
        hosts = sorted(a for a, sd in arch.items() if sid in sd.catalog_scenarios and pk_ok[a][0])
        if sid in pending:
            cls, why = "pending_approval", f"engine-derived rule {pending[sid]} awaits the owner's approval (inactive)"
        elif sid not in active:
            cls, why = "missing_capability", f"no live evidence rule; unbound v2 capabilities: {unbound or 'none'}"
        elif not hosts:
            cls, why = "missing_fixture", "rule exists but no executable package/state hosts it"
        elif sid in lookup_only:
            cls, why = "runnable_lookup_only", f"live evidence {[r['tool'] for r in active[sid]]} is a lookup; event needs {unbound or caps}"
        else:
            cls, why = "runnable_event", f"evidence {[r['tool'] for r in active[sid]]} in packages {hosts}"
        scen[sid] = {"title": s["original_source_title"], "class": cls, "why": why, "v2_capabilities": caps, "unbound_capabilities": unbound,
                     "bound": {c: binds.get(c) for c in caps if binds.get(c)}, "packages": hosts, "risk_tier": s["execution_contract"].get("risk_tier"),
                     "v2_evidence_types": s["execution_contract"].get("evidence_types"), "in_live_catalogue": sid in live_ids}
    comp = {}
    for cid, c in V2C.items():
        ec = c["execution_contract"]; issues = []
        if ec.get("mode") != "single_call_conditional" or any(p.get("session_scope") != "same_session" for p in c["paths"]):
            issues.append(("linked_session", f"mode {ec.get('mode')}; Method C runs one session"))
        if ec.get("cross_use_case_authority_gate"):
            issues.append(("policy_gate", "cross-use-case authority gate (role handoff policy) required by v2"))
        nodes = sorted({n for p in c["paths"] for n in p["scenario_ids"]})
        bad = {n: scen[n]["class"] for n in nodes if scen[n]["class"] != "runnable_event"}
        pkg = sorted(a for a, sd in arch.items() if sd.composite == cid and pk_ok[a][0])
        if not issues and not bad and pkg:
            cls = "runnable_event"
        elif not issues and pkg and set(bad.values()) <= {"runnable_lookup_only"}:
            cls = "runnable_lookup_only_nodes"
        else:
            cls = (issues[0][0] if issues else (sorted(set(bad.values()) - {"runnable_lookup_only"}) or ["missing_fixture"])[0])
        comp[cid] = {"flow": c.get("active_flow_description"), "class": cls, "issues": [f"{k}: {v}" for k, v in issues],
                     "node_classes": {n: scen[n]["class"] for n in nodes}, "packages": pkg, "paths": [p["path_id"] for p in c["paths"]],
                     "v2_status": ec.get("status"), "authority_gate": bool(ec.get("cross_use_case_authority_gate"))}
    live_edges = {(t.from_scenario, t.to_scenario) for t in cat.transitions}
    trans = {tid: {"from": t["from_scenario"], "to": t["to_scenario"], "in_live_catalogue": (t["from_scenario"], t["to_scenario"]) in live_edges,
                   "state": t["transition_contract"]["state"], "lineage": t.get("source_lineage", "original"),
                   "both_ends_runnable_event": scen[t["from_scenario"]]["class"] == "runnable_event" and scen[t["to_scenario"]]["class"] == "runnable_event"}
             for tid, t in V2T.items()}
    count = lambda d, k: {x: sum(1 for v in d.values() if v[k] == x) for x in sorted({v[k] for v in d.values()})}
    out = {"version": "metadata-v2-adapter/1", "package": {"version": man["version"], "status": man["status"], "manifest_sha256_verified": all(sha_ok.values()),
                                                           "files_checked": len(sha_ok)},
           "summary": {"scenarios": count(scen, "class"), "compositions": count(comp, "class"),
                       "transitions": {"total": len(trans), "in_live_catalogue": sum(t["in_live_catalogue"] for t in trans.values()),
                                       "new_hypothesis": [k for k, t in trans.items() if not t["in_live_catalogue"]],
                                       "both_ends_runnable_event": sum(t["both_ends_runnable_event"] for t in trans.values())},
                       "runnable_event_scenarios": sorted(k for k, v in scen.items() if v["class"] == "runnable_event"),
                       "runnable_lookup_only_scenarios": sorted(k for k, v in scen.items() if v["class"] == "runnable_lookup_only"),
                       "runnable_event_compositions": sorted(k for k, v in comp.items() if v["class"] == "runnable_event"),
                       "compositions_with_lookup_only_nodes": sorted(k for k, v in comp.items() if v["class"] == "runnable_lookup_only_nodes"),
                       "packages": {a: {"executable": ok, "why": w} for a, (ok, w) in pk_ok.items()}},
           "scenarios": scen, "compositions": comp, "transitions": trans}
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps(out["summary"], indent=1))


if __name__ == "__main__":
    main()
