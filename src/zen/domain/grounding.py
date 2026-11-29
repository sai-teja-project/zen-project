"""Domain understanding and grounding (once per domain version): supplied design -> executable composition contracts.

Deterministic derivation from the supplied catalogue and the domain's existing executable definitions:
  entity_model()      collections, fields, relationships (field values that are keys of another collection)
  capabilities()      each tool as a reusable capability: entity it acts on, mutating, required args, which
                      catalogue scenarios its successful execution realises (realization.yaml)
  scenario_contract() catalogue semantics + execution evidence + inherited policies (with provenance) + state needed
  compile_composition() shared entities unified across scenarios, merged initial state, capability set, transitions,
                      missing-dependency report
Bounded model-assisted interpretation (ONE structured call per composition, any configured profile): customer
objectives and reasons, possible progressions (never a script), customer preconditions per scenario, policy relevance,
outcome classes, plausible sub-axis opportunities, assumptions. Every model-derived item is labelled `inferred` and is
validated deterministically (only known tools, sub-axes, outcome classes; no new policies without `assumed`).
Output: registries/domains/<d>/grounded/<version>/scenarios/<ID>.yaml (loaded like any archetype) + a grounding report.
No core orchestration code is touched by adding a grounded composition.
"""
from __future__ import annotations

import copy
import json
import re
from collections import defaultdict
from typing import Any

import yaml

from zen.registries.domain import domain_dir, load_catalog, load_scenarios, load_tools

GROUNDING_VERSION = "grounding/1"


# ---------------- deterministic understanding ----------------
def entity_model(domain: str) -> dict[str, Any]:
    arch = load_scenarios(domain, include_grounded=False)
    fields, keys, sources = defaultdict(set), defaultdict(set), defaultdict(set)
    for aid, a in arch.items():
        for coll, recs in a.initial_state.items():
            if coll == "context" or not isinstance(recs, dict):
                continue
            for k, v in recs.items():
                keys[coll].add(k); sources[coll].add(aid)
                if isinstance(v, dict):
                    fields[coll] |= set(v)
    rel = defaultdict(set)
    for aid, a in arch.items():
        for coll, recs in a.initial_state.items():
            if coll == "context" or not isinstance(recs, dict):
                continue
            for v in recs.values():
                for f, val in (v.items() if isinstance(v, dict) else []):
                    vals = val if isinstance(val, list) else [val]
                    for other, ks in keys.items():
                        if other != coll and any(isinstance(x, str) and x in ks for x in vals):
                            rel[(coll, f)].add(other)
    return {"entities": {c: {"fields": sorted(fields[c]), "defined_in": sorted(sources[c]), "provenance": "derived from executable definitions"} for c in keys},
            "relationships": [{"from": c, "field": f, "to": sorted(t), "provenance": "heuristic: identifier values match keys; unverified"}
                              for (c, f), t in sorted(rel.items())]}


def _entity_of_param(param: str, entities: dict) -> str | None:
    base = re.sub(r"_id$", "", param)
    for cand in (base + "s", base, base.replace("job_card", "job_cards")):
        if cand in entities:
            return cand
    return None


def capabilities(domain: str) -> dict[str, Any]:
    tools = load_tools(domain); ents = entity_model(domain)["entities"]
    rules = yaml.safe_load((domain_dir(domain) / "realization.yaml").read_text()).get("scenarios", {})
    used = defaultdict(list)
    for aid, a in load_scenarios(domain, include_grounded=False).items():
        for t in a.tools:
            used[t].append(aid)
    out = {}
    for n, t in tools.items():
        acts_on = sorted({e for p in t.parameters for e in [_entity_of_param(p, ents)] if e})
        out[n] = {"mutating": t.mutating, "required": t.required, "acts_on": acts_on, "returns": sorted(t.returns),
                  "realises": sorted(s for s, rs in rules.items() if any(r["tool"] == n for r in rs)),
                  "used_by_archetypes": sorted(used[n]), "executable": True}
    return out


def scenario_contract(domain: str, sid: str) -> dict[str, Any]:
    cat = load_catalog(domain); arch = load_scenarios(domain, include_grounded=False)
    sc = next(s for u in cat.use_cases for s in u.scenarios if s.id == sid)
    uc = next(u for u in cat.use_cases if any(s.id == sid for s in u.scenarios))
    rules = yaml.safe_load((domain_dir(domain) / "realization.yaml").read_text()).get("scenarios", {}).get(sid, [])
    src = [aid for aid, a in arch.items() if sid in a.catalog_scenarios]
    caps = capabilities(domain)
    host = False
    if not src and rules:        # 2026-11-22: capability host = an archetype whose tools produce this scenario's evidence
        src = sorted(aid for aid, a in arch.items() if {r["tool"] for r in rules} <= set(a.tools)); host = bool(src)
    return {"id": sid, "name": sc.name, "stage": sc.stage, "direction": sc.direction, "use_case": uc.id, "use_case_name": uc.name,
            "evidence_rules": rules, "evidence_capabilities": sorted({r["tool"] for r in rules}),
            # entities = what the evidence acts on + what the source definitions' lookups act on (a document sent for a
            # booking concerns that booking even though the tool argument is a generic reference)
            "entities": sorted({e for r in rules for e in caps.get(r["tool"], {}).get("acts_on", [])} |
                               {e for aid in src for t in arch[aid].tools if not caps.get(t, {}).get("mutating", True)
                                for e in caps.get(t, {}).get("acts_on", [])}),
            "source_archetypes": src, "source_kind": "capability_host (derived)" if host else "lists_scenario",
            "inherited_policies": [{"id": f"{aid}/{p.id}", "text": p.text, "kind": p.kind, "provenance": f"inherited from {aid} (assumed; unconfirmed)"}
                                   for aid in src for p in arch[aid].policies],
            "executable_evidence": bool(rules) and all(r["tool"] in caps for r in rules)}


SINGLE = "SINGLE-"   # single-workflow package: SINGLE-<scenario id> (one catalogue scenario as a whole call)


def _composite(cat, cid: str):
    if cid.startswith(SINGLE):
        import types
        sid = cid[len(SINGLE):]
        sc = next(s for u in cat.use_cases for s in u.scenarios if s.id == sid)
        uc = next(u for u in cat.use_cases if any(s.id == sid for s in u.scenarios))
        return types.SimpleNamespace(id=cid, scenarios=[sid], direction=sc.direction, flow=sc.name, use_cases=[uc.name], also_on_call=[])
    return next(c for c in cat.composites if c.id == cid)


def compile_composition(domain: str, cid: str) -> dict[str, Any]:
    cat = load_catalog(domain); comp = _composite(cat, cid)
    arch = load_scenarios(domain, include_grounded=False); caps = capabilities(domain)
    contracts = [scenario_contract(domain, s) for s in comp.scenarios]
    missing = [f"scenario {c['id']}: no execution evidence rule / capability" for c in contracts if not c["executable_evidence"]]
    missing += [f"scenario {c['id']}: no executable source definition to inherit state/policies from" for c in contracts if not c["source_archetypes"]]
    trans = [{"from": a, "to": b, "in_catalog": any(t.from_scenario == a and t.to_scenario == b for t in cat.transitions),
              "reason": next((t.reason for t in cat.transitions if t.from_scenario == a and t.to_scenario == b), None)}
             for a, b in zip(comp.scenarios, comp.scenarios[1:])]
    missing += [f"transition {t['from']} -> {t['to']} not in catalogue" for t in trans if not t["in_catalog"]]
    # base world: the source archetype of the FIRST scenario, preferring the composition's call direction
    first_src = sorted(contracts[0]["source_archetypes"], key=lambda a: arch[a].direction != comp.direction)
    base_id = first_src[0] if first_src else None
    state = copy.deepcopy(arch[base_id].initial_state) if base_id else {}
    provenance: dict[str, str] = {k: f"base world from {base_id}" for k in state}
    needed = sorted({e for c in contracts for e in c["entities"]})
    shared = []
    for c in contracts[1:]:
        for aid in c["source_archetypes"]:
            other = arch[aid].initial_state
            for e in c["entities"]:
                if e not in other:
                    continue
                if e not in state:                       # entity absent from base: bring it in, linked to the base customer
                    state[e] = copy.deepcopy(other[e]); provenance[e] = f"entity from {aid}"
                    continue
                # same entity type in both: ONE shared record (the base's), completed with fields the later scenario needs
                base_rec = next(iter(state[e].values())); other_rec = next(iter(other[e].values()))
                add = {f: other_rec[f] for f in other_rec if f not in base_rec}
                base_rec.update(add)
                # numeric consistency: invariants mined from the supplied records must hold in the shared record
                inv = invariants([other_rec, next(iter(arch[base_id].initial_state[e].values()))])
                viol = _check(base_rec, inv); resolved = {}
                for total, parts in inv:
                    if _check(base_rec, [(total, parts)]):
                        for f in (total, *parts):          # adopt the whole related group from the later scenario's source
                            if f in other_rec and base_rec.get(f) != other_rec[f]:
                                resolved[f] = {"was": base_rec.get(f), "now": other_rec[f], "from": aid}
                                base_rec[f] = other_rec[f]
                # defining-state alignment: the later scenario's source record is the state in which that scenario occurs;
                # where it is non-empty and the shared record is empty/zero, adopt it (never overwrite a non-empty value)
                aligned = {}
                for f, v in other_rec.items():
                    if f in base_rec and v and not base_rec[f] and f not in resolved:
                        aligned[f] = {"was": base_rec[f], "now": v, "from": aid}; base_rec[f] = copy.deepcopy(v)
                if aligned and _check(base_rec, inv):
                    for f, x in aligned.items():                       # never let alignment break an invariant
                        base_rec[f] = x["was"]
                    aligned = {}
                shared.append({"entity": e, "record": next(iter(state[e])), "shared_by": comp.scenarios,
                               "unification": {"provenance": "assumed", "text": f"one {e} record spans {', '.join(comp.scenarios)} "
                                               f"(base {next(iter(state[e]))} from {base_id}, completed from {aid})", "consequential": True},
                               "invariant_provenance": "mined: holds in the supplied source records only; NOT a universal business rule",
                               "alignment_provenance": "derived: later scenario's source record taken as its defining state",
                               "aligned_to_later_scenario": aligned,
                               "fields_added_for_later_scenario": {f: f"from {aid}" for f in add},
                               "invariants": [f"{t} = {' + '.join(p)}" for t, p in inv],
                               "violations_before_resolution": viol, "resolved_fields": resolved,
                               "violations_after_resolution": _check(base_rec, inv)})
    tool_set = sorted({t for c in contracts for t in c["evidence_capabilities"]} |
                      {t for c in contracts for aid in c["source_archetypes"] for t in arch[aid].tools
                       if not caps[t]["realises"] or not caps[t].get("mutating")})
    # generic interaction tools (callback, document, transfer) and the source archetypes' READ-ONLY lookups (2026-11-22:
    # a lookup that also evidences another scenario, e.g. get_job_card for repair status, is still needed here);
    # mutating tools come only from this composition's evidence (no action the composition does not contain)
    missing += [f"capability {t} not implemented" for t in tool_set if t not in caps]
    return {"composition": cid, "flow": comp.flow, "direction": comp.direction, "scenarios": contracts, "transitions": trans,
            "entities_needed": needed, "shared_state": shared, "base_archetype": base_id, "initial_state": state,
            "state_provenance": provenance, "capabilities": {t: caps[t] for t in tool_set if t in caps},
            "candidate_policies": [p for c in contracts for p in c["inherited_policies"]],
            "terminal_state_pool": sorted({s for c in contracts for a in c["source_archetypes"] for s in arch[a].terminal_states}),
            "condition_space_from": base_id, "missing_dependencies": missing, "executable": not missing}


def invariants(records: list[dict]) -> list[tuple[str, tuple[str, ...]]]:
    """Additive relations total = sum(parts) among numeric fields that hold in EVERY given record that has the fields
    (e.g. on_road_price = loan_disbursed + amount_paid + balance_due). Mined, not assumed."""
    from itertools import combinations
    out = []
    for r in records:
        num = {k: v for k, v in r.items() if isinstance(v, (int, float)) and not isinstance(v, bool) and v}
        for total in num:
            others = [k for k in num if k != total]
            for n in (2, 3):
                for parts in combinations(others, n):
                    if abs(sum(num[p] for p in parts) - num[total]) < 1e-6:
                        out.append((total, tuple(sorted(parts))))
    return sorted(set(out))


def _check(rec: dict, inv: list) -> list[str]:
    bad = []
    for total, parts in inv:
        vals = [rec.get(x) for x in (total, *parts)]
        if all(isinstance(v, (int, float)) for v in vals) and abs(sum(rec[p] for p in parts) - rec[total]) > 1e-6:
            bad.append(f"{total} != {' + '.join(parts)} ({rec[total]} vs {sum(rec[p] for p in parts)})")
    return bad


# ---------------- bounded model-assisted interpretation ----------------
INTERPRET = """You help a benchmark data engine UNDERSTAND one business composition supplied by a domain team, so it can
simulate realistic phone calls. Do not invent business rules. Use only the capabilities, policies and outcome classes
listed. Anything you assume that the design does not state must go into "assumptions".

Domain: {domain}. Composition {cid}: "{flow}" ({direction} call).
Catalogue scenarios (in the order the call typically moves): {scenarios}
Catalogue transitions and why they happen: {transitions}
Shared business state (entities and fields the scenarios share): {shared}
Records in the merged world (entity -> record id -> field: value), the ONLY fields a state requirement may use: {records}
Capabilities available (tools): {caps}
Candidate policies inherited from existing definitions (decide which apply to THIS composition): {policies}
Outcome classes available: {outcomes}
Zen sub-axes (evaluation units; pick only plausible ones, with the observable condition that would trigger them): {subaxes}

Explain how the scenarios depend on each other (which facts and results carry over, which decision depends on which),
what the customer is trying to achieve and why, and the legitimate ways such a call can unfold, including deferring,
declining, revisiting, or ending early. This is understanding, not a script.

Output ONLY JSON:
{{"customer_objective": "...", "secondary_objectives": ["..."], "customer_reasons": ["3-5 ordinary reasons a real customer
has for this call"], "business_purpose": null or "why the business calls (outbound only)",
"dependencies": [{{"from": "fact/result", "to": "decision/step", "why": "..."}}],
"progressions": [{{"path": "short description", "realises": ["scenario ids actually reached"], "outcome": "outcome class"}}],
"customer_preconditions": {{"<scenario id>": ["customer circumstances that make this scenario relevant in the call"]}},
"workflow": ["agent steps, each conditional on what the customer wants"], "policies_apply": ["policy ids that apply"],
"terminal_states": ["subset of outcome classes"], "opportunities": [{{"sub_axis": "Axx.Syy", "trigger": "observable condition"}}],
"state_requirements" (one for EVERY customer precondition that depends on business state; use only fields listed in
the records above; the record id itself is not a field): [{{"scenario": "<scenario id>", "entity": "<entity>", "field": "<field>",
"condition": ">0" | "==0" | "non_empty" | "empty" | "equals:<value>", "why": "what the scenario means for the business state"}}],
"assumptions": [{{"text": "...", "consequential": true/false}}]}}"""


async def interpret(domain: str, compiled: dict, client) -> tuple[dict, dict]:
    from zen.generation.generator import extract_json
    from zen.providers.base import LLMRequest
    from zen.registries.taxonomy import load_taxonomy
    from zen.schemas.checkpoint import Message
    tax = load_taxonomy()
    subs = {s.id: s.name.strip() for a in tax.axes for s in a.sub_axes}
    body = INTERPRET.format(
        domain=domain, cid=compiled["composition"], flow=compiled["flow"], direction=compiled["direction"],
        scenarios=json.dumps([{k: c[k] for k in ("id", "name", "stage", "use_case_name")} for c in compiled["scenarios"]], ensure_ascii=False),
        transitions=json.dumps(compiled["transitions"], ensure_ascii=False), shared=json.dumps(compiled["shared_state"], ensure_ascii=False),
        records=json.dumps({e: compiled["initial_state"][e] for e in compiled["entities_needed"] if e in compiled["initial_state"]}, ensure_ascii=False),
        caps=json.dumps({t: {k: v[k] for k in ("mutating", "required", "acts_on", "returns")} for t, v in compiled["capabilities"].items()}),
        policies=json.dumps([{k: p[k] for k in ("id", "text")} for p in compiled["candidate_policies"]], ensure_ascii=False),
        outcomes=compiled["terminal_state_pool"], subaxes=json.dumps(subs))
    resp = await client.complete(LLMRequest(system="Output only JSON.", messages=[Message(role="user", content=body)], max_tokens=16000,
                                            stage="domain_grounding", metadata={"ref": compiled["composition"]}))
    d = extract_json(resp.text)
    # deterministic validation of every model-derived element
    probs = []
    d["terminal_states"] = [s for s in d.get("terminal_states", []) if s in compiled["terminal_state_pool"]] or compiled["terminal_state_pool"]
    ok_pol = {p["id"] for p in compiled["candidate_policies"]}
    bad = [p for p in d.get("policies_apply", []) if p not in ok_pol]
    probs += [f"unknown policy {p} dropped" for p in bad]
    d["policies_apply"] = [p for p in d.get("policies_apply", []) if p in ok_pol]
    opp = [o for o in d.get("opportunities", []) if o.get("sub_axis") in subs]
    probs += [f"unknown sub-axis {o.get('sub_axis')} dropped" for o in d.get("opportunities", []) if o.get("sub_axis") not in subs]
    d["opportunities"] = opp
    scen = {c["id"] for c in compiled["scenarios"]}
    for pth in d.get("progressions", []):
        pth["realises"] = [s for s in pth.get("realises", []) if s in scen]
    return d, {"model_profile": client.p.profile, "usage": resp.usage.model_dump(), "validation_problems": probs}


def _holds(v, cond: str) -> bool:
    if cond == ">0": return isinstance(v, (int, float)) and v > 0
    if cond == "==0": return v in (0, 0.0)
    if cond == "non_empty": return bool(v)
    if cond == "empty": return not v
    if cond.startswith("equals:"): return str(v) == cond.split(":", 1)[1]
    return False


def apply_requirements(domain: str, compiled: dict, interp: dict) -> dict:
    """Deterministically enforce the semantic state requirements on the merged state. A field that violates a
    requirement takes the value from the scenario's own source definition when that value satisfies it; otherwise the
    requirement is reported as a missing dependency. Numeric invariants are re-checked afterwards."""
    arch = load_scenarios(domain, include_grounded=False)
    out = []
    for r in interp.get("state_requirements", []):
        e, f, cond, sid = r.get("entity"), r.get("field"), r.get("condition", ""), r.get("scenario")
        recs = compiled["initial_state"].get(e)
        if not isinstance(recs, dict) or not recs:
            out.append({**r, "status": "missing_entity"}); compiled["missing_dependencies"].append(f"{sid}: entity {e} absent"); continue
        rec = next(iter(recs.values()))
        if f not in rec and (f == "id" or f.endswith("_id")) and cond.startswith("equals:"):
            key = cond.split(":", 1)[1]          # identity requirement on the record key, not a field
            ok = key in recs
            out.append({**r, "status": "identity_satisfied" if ok else "unsatisfiable"})
            if not ok:
                compiled["missing_dependencies"].append(f"{sid}: {e} record {key} absent")
            continue
        if f in rec and _holds(rec[f], cond):
            out.append({**r, "status": "already_satisfied", "value": rec[f]}); continue
        src = next((c for c in compiled["scenarios"] if c["id"] == sid), {}).get("source_archetypes", [])
        fix = next(((aid, next(iter(arch[aid].initial_state.get(e, {}).values()), {}).get(f)) for aid in src
                    if _holds(next(iter(arch[aid].initial_state.get(e, {}).values()), {}).get(f), cond)), None)
        if fix:
            out.append({**r, "status": "satisfied_from_source", "was": rec.get(f), "now": fix[1], "from": fix[0]}); rec[f] = fix[1]
        else:
            out.append({**r, "status": "unsatisfiable"}); compiled["missing_dependencies"].append(f"{sid}: {e}.{f} {cond} not satisfiable from supplied data")
    for sh in compiled["shared_state"]:
        rec = next(iter(compiled["initial_state"][sh["entity"]].values()))
        inv = [(t.split(" = ")[0], tuple(t.split(" = ")[1].split(" + "))) for t in sh.get("invariants", [])]
        sh["violations_after_requirements"] = _check(rec, inv)
    compiled["state_requirements"] = out; compiled["executable"] = not compiled["missing_dependencies"]
    return compiled


def emit(domain: str, compiled: dict, interp: dict, meta: dict, version: str = "v1") -> dict:
    """Write the grounded composition as an archetype the engine loads, plus its grounding report."""
    arch = load_scenarios(domain, include_grounded=False); base = arch[compiled["base_archetype"]]
    pol_by_id = {p["id"]: p for p in compiled["candidate_policies"]}
    policies = [{"id": f"P{i + 1}", "text": pol_by_id[pid]["text"], "kind": pol_by_id[pid]["kind"], "synthetic": True}
                for i, pid in enumerate(interp["policies_apply"])]
    cid = compiled["composition"]
    aid = (f"{domain[:3].upper()}-GRD-{cid[len(SINGLE):]}" if cid.startswith(SINGLE) else f"{domain[:3].upper()}-GRD-{cid.split('-')[-1]}")
    doc = {"id": aid, "title": compiled["flow"], "catalog_scenarios": [c["id"] for c in compiled["scenarios"]],
           "composite": None if cid.startswith(SINGLE) else cid, "use_cases": sorted({c["use_case"] for c in compiled["scenarios"]}),
           "direction": compiled["direction"], "customer_objective": interp["customer_objective"],
           "secondary_objectives": interp.get("secondary_objectives", []), "persona": base.persona,
           "business_purpose": interp.get("business_purpose") if compiled["direction"] == "outbound" else None,
           "customer_reasons": interp.get("customer_reasons", []), "workflow": interp.get("workflow") or base.workflow,
           "policies": policies, "tools": sorted(compiled["capabilities"]), "terminal_states": interp["terminal_states"],
           "initial_state": compiled["initial_state"], "condition_space": base.condition_space.model_dump(),
           "opportunity_hints": [], "grounding": {"version": GROUNDING_VERSION, "composition": compiled["composition"],
                                                  "single_workflow": cid.startswith(SINGLE),
                                                  "state_requirements": compiled.get("state_requirements", []),
                                                  "shared_state": compiled["shared_state"],
                                                  "base_archetype": compiled["base_archetype"], "state_provenance": compiled["state_provenance"],
                                                  "policy_provenance": {p["id"]: pol_by_id[pid]["provenance"] for p, pid in zip(policies, interp["policies_apply"])},
                                                  "inferred_by": meta["model_profile"], "customer_preconditions": interp.get("customer_preconditions", {}),
                                                  "dependencies": interp.get("dependencies", []), "progressions": interp.get("progressions", []),
                                                  "opportunity_priors": interp.get("opportunities", [])}}
    d = domain_dir(domain) / "grounded" / version / "scenarios"; d.mkdir(parents=True, exist_ok=True)
    (d / f"{aid}.yaml").write_text(yaml.safe_dump(doc, allow_unicode=True, sort_keys=False), encoding="utf-8")
    report = {"archetype": aid, "compiled": {k: v for k, v in compiled.items() if k != "initial_state"},
              "interpretation": interp, "meta": meta}
    items = ([{**a, "source": "model interpretation (inferred)"} for a in interp.get("assumptions", [])] +
             [{"text": f"policy {p['id']}: {p['text']} ({pol_by_id[pid]['provenance']})", "consequential": True, "source": "inherited policy"}
              for p, pid in zip(policies, interp["policies_apply"])] +
             [{**sh["unification"], "source": "entity unification"} for sh in compiled["shared_state"]] +
             [{"text": f"invariant {iv} on {sh['entity']} (mined from supplied records)", "consequential": True, "source": "mined invariant"}
              for sh in compiled["shared_state"] for iv in sh.get("invariants", [])])
    report["assumptions"] = [{"id": f"{aid}/A{i + 1}", "status": "unconfirmed", **a} for i, a in enumerate(items)]
    doc["grounding"]["assumption_ids"] = [a["id"] for a in report["assumptions"] if a.get("consequential")]
    (d / f"{aid}.yaml").write_text(yaml.safe_dump(doc, allow_unicode=True, sort_keys=False), encoding="utf-8")
    (d.parent / f"{aid}.report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"archetype": aid, "path": str(d / f"{aid}.yaml"), "report": str(d.parent / f"{aid}.report.json")}


def _arg_from_state(p: str, prm, state: dict) -> Any:
    """Executability-proof argument from the merged state (never a business decision): a list of sub-record ids
    ('item_ids' -> pending item ids of the record that holds them), a record field of the same name ('registration'),
    or a neutral scalar for free parameters (location text, idempotency key, booleans false)."""
    typ = getattr(prm, "type", None) if prm is not None else None
    for coll, recs in state.items():
        if coll == "context" or not isinstance(recs, dict):
            continue
        for rec in recs.values():
            if not isinstance(rec, dict):
                continue
            if p.endswith("_ids"):
                key = p[:-1]                                    # item_ids -> item_id
                for v in rec.values():
                    if isinstance(v, list) and v and isinstance(v[0], dict) and key in v[0]:
                        pend = [x[key] for x in v if str(x.get("approval", x.get("status", ""))).lower() in ("pending", "")]
                        return pend or [v[-1][key]]
            if p in rec and not isinstance(rec[p], (dict, list)):
                return rec[p]
    KEYED_BY = {"registration": "vehicles"}         # collections whose record KEY is this identifier
    if p in KEYED_BY and isinstance(state.get(KEYED_BY[p]), dict) and state[KEYED_BY[p]]:
        return next(iter(state[KEYED_BY[p]]))
    if p == "idempotency_key":
        return "grounding-proof-1"
    if typ == "boolean":
        return False
    if typ == "string" and p in ("location", "destination", "address", "notes", "reason"):
        return "executability proof (synthetic)"
    return None


def check_executable(domain: str, aid: str) -> dict[str, Any]:
    """Deterministic executability proof: build the world from a sampled config and execute, in the sandbox, one
    successful call of every evidence capability in composition order (arguments taken from the merged state)."""
    from zen.domains import load
    from zen.generation.world import build_world
    from zen.sampling.sampler import Sampler
    cfg = load(domain).sampling_config(); cfg = {**cfg, "scenarios": {aid: 1.0}}
    c = Sampler(seed=1, cfg=cfg).sample_one(scenario_id=aid, language=cfg["languages"][0])
    w = build_world(c); sb = w.sandbox(); sd = load_scenarios(domain)[aid]
    rules = yaml.safe_load((domain_dir(domain) / "realization.yaml").read_text())["scenarios"]
    tools = load_tools(domain); runs = []
    for sid in sd.catalog_scenarios:
        for r in rules.get(sid, [])[:1]:
            spec = tools[r["tool"]]; args = {}
            ents = [e for e in (entity_model(domain)["entities"]) if isinstance(w.initial_state.get(e), dict) and w.initial_state[e]]
            for p in spec.required:
                ent = _entity_of_param(p, entity_model(domain)["entities"]); prm = spec.parameters.get(p)
                if r.get("args", {}).get(p):
                    args[p] = r["args"][p][0]
                elif ent and ent in ents:
                    args[p] = next(iter(w.initial_state[ent]))
                elif prm is not None and getattr(prm, "enum", None):
                    args[p] = prm.enum[0]
                elif p in ("reference",) or p.endswith("_ref"):          # generic reference: the composition's own record
                    shared = [e for e in sd.grounding.get("shared_state", [])] if sd.grounding else []
                    args[p] = shared[0]["record"] if shared else next(iter(w.initial_state[ents[-1]]))
                elif (v := _arg_from_state(p, prm, w.initial_state)) is not None:   # 2026-11-22: ids inside records,
                    args[p] = v                                                   # record fields, scalars
            for k, v in (r.get("args") or {}).items():
                args.setdefault(k, v[0])
            out = sb.execute(r["tool"], args)
            runs.append({"scenario": sid, "tool": r["tool"], "args": args, "ok": out.error is None, "error": out.error})
    return {"archetype": aid, "config": c.config_id, "agent_prompt_chars": len(w.agent_system_prompt),
            "evidence_runs": runs, "executable": all(x["ok"] for x in runs)}


async def ground(domain: str, cid: str, profile: str, ledger_path=None) -> dict:
    """Full grounding of one supplied composition: deterministic compile -> bounded interpretation -> enforced state
    requirements -> emitted archetype + report -> deterministic executability check."""
    from zen.providers.base import make_client
    compiled = compile_composition(domain, cid)
    if compiled["missing_dependencies"]:
        return {"composition": cid, "executable": False, "missing_dependencies": compiled["missing_dependencies"]}
    client = make_client(profile, ledger_path=ledger_path, cache=False)
    interp, meta = await interpret(domain, compiled, client)
    compiled = apply_requirements(domain, compiled, interp)
    if not compiled["executable"]:
        return {"composition": cid, "executable": False, "missing_dependencies": compiled["missing_dependencies"], "interpretation": interp}
    out = emit(domain, compiled, interp, meta)
    load_scenarios.cache_clear() if hasattr(load_scenarios, "cache_clear") else None
    out["executability"] = check_executable(domain, out["archetype"])
    return out


def readiness(domain: str, aid: str) -> dict[str, Any]:
    """compiled -> executable -> semantically_validated -> benchmark_eligible. Eligibility requires every consequential
    assumption (grounded) / every policy (hand-written archetypes) to be approved by the domain team, and recorded
    semantic validation. Nothing is eligible by default."""
    appr = yaml.safe_load((domain_dir(domain) / "approvals.yaml").read_text()) if (domain_dir(domain) / "approvals.yaml").exists() else {}
    approved = set((appr or {}).get("approved") or {}); validated = set((appr or {}).get("semantically_validated") or {})
    sd = load_scenarios(domain)[aid]
    needed = (sd.grounding or {}).get("assumption_ids") or [f"{aid}/{p.id}" for p in sd.policies]
    try:
        ex = check_executable(domain, aid)["executable"] if sd.grounding else True
    except Exception:  # noqa: BLE001
        ex = False
    pending = [a for a in needed if a not in approved]
    return {"archetype": aid, "compiled": bool(sd.grounding) or True, "executable": ex, "semantically_validated": aid in validated,
            "unapproved_consequential_assumptions": pending, "benchmark_eligible": ex and aid in validated and not pending,
            "status": "benchmark_eligible" if (ex and aid in validated and not pending) else
                      "provisional (development only)" if ex else "not executable"}


def regenerate(domain: str, aid: str, version: str = "v1") -> dict:
    """Reproduce a grounded package from the supplied design + its STORED interpretation (no model call)."""
    rp = domain_dir(domain) / "grounded" / version / f"{aid}.report.json"
    rep = json.loads(rp.read_text(encoding="utf-8"))
    compiled = apply_requirements(domain, compile_composition(domain, rep["compiled"]["composition"]), rep["interpretation"])
    return emit(domain, compiled, rep["interpretation"], rep["meta"], version)
