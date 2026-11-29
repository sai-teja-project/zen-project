"""Situation-to-sandbox grounding preflight (grounding/1, 2026-11-22). Runs BEFORE a conversation begins.

Root cause it addresses (final-hi-20261122): synthesized customers did not match the sandbox world they called into
(12 of 19 situations used a different name from the account holder; customers who "know their registration" without
the value invented one; an invented registration in the roadside call). Calls then collapsed into failed lookups and
transfers before any designed opportunity could arise, and the agent retried the same failing lookup.

Checks (error = the situation is not realised; nothing is silently repaired):
  identity_mismatch            the customer's name is not the account holder's, the recipient is the intended person,
                               and no grounding exception declares it
  unknown_identifier           an identifier in the customer's own knowledge/history/reason does not exist in the world
                               (canonical comparison), and no exception declares it
  vehicle_mismatch             a vehicle model the customer talks about as theirs is not a vehicle in the world
  planned_scenario_unexecutable  a planned scenario's evidence action cannot run against this world (dry run on a copy)
  pending_approval             the package needs a catalogue rule that awaits the domain owner's approval
Deliberate departures are declared in situation.grounding_exceptions with a kind:
  wrong_identifier (the customer misremembers a reference), unauthorized_recipient (someone else, not authorised),
  failed_lookup (the business record is genuinely missing), unknown_to_customer (they do not have the value at hand).
account_facts(): the canonical facts the account holder has on their own documents and messages, given to the customer
simulator so that it never invents them (it may still misremember where an exception says so)."""
from __future__ import annotations

import json
import re
from typing import Any

import yaml

VERSION = "grounding/1"
ID_RE = re.compile(r"\b(?:[A-Z]{2,4}-?\d{3,}|[A-Z]{2}\s?\d{1,2}\s?[A-Z]{1,3}\s?\d{3,4})\b")
MODELS = ["Creta", "Venue", "i20", "i10", "Verna", "Nexon", "Punch", "Harrier", "Swift", "Baleno", "Brezza", "Dzire", "Ertiga",
          "Amaze", "Seltos", "Sonet", "XUV700", "XUV300", "Scorpio", "Thar", "Innova", "Fortuner", "Alto", "WagonR", "Kiger"]
KNOWN_TO_CUSTOMER = {"vehicles": "registration", "bookings": "booking reference (from the booking SMS)",
                     "complaints": "complaint reference (from the complaint SMS)", "appointments": "appointment"}


def canon(s: Any) -> str:
    return re.sub(r"[^A-Z0-9]", "", str(s).upper())


def _world(sit):
    from zen.simulation.situation import build
    return build(sit)


def _holder(state: dict) -> tuple[str | None, dict]:
    cs = state.get("customers") or {}
    if not cs:
        return None, {}
    cid = next(iter(cs))
    return cid, cs[cid]


def account_facts(sit, state: dict | None = None) -> dict[str, Any]:
    """What the account holder has on their own documents/SMS, canonical. A third party gets only the holder's name."""
    state = state if state is not None else _world(sit).initial_state
    cid, cust = _holder(state)
    exc = {canon(e.get("identifier", "")): e for e in sit.grounding_exceptions}
    if (sit.recipient or {}).get("answered_by") == "third_party":
        return {"account_holder_name": cust.get("name"), "note": "you are not the account holder; you know their name and what they told you"}
    facts: dict[str, Any] = {"your_name_on_the_account": cust.get("name")}
    vs = []
    for reg, v in (state.get("vehicles") or {}).items():
        if isinstance(v, dict):
            vs.append({"registration": reg, "model": v.get("model")})
    if vs:
        facts["your_vehicles"] = vs
    for coll, label in KNOWN_TO_CUSTOMER.items():
        if coll in ("vehicles",):
            continue
        recs = state.get(coll) or {}
        if isinstance(recs, dict) and recs:
            facts[label] = [k for k in recs]
    for k in list(facts):                       # declared exceptions: the customer does not hold / misremembers it
        if isinstance(facts[k], list):
            facts[k] = [x for x in facts[k] if not (isinstance(x, str) and canon(x) in exc and exc[canon(x)].get("kind") == "unknown_to_customer")]
    wrong = [e for e in sit.grounding_exceptions if e.get("kind") == "wrong_identifier"]
    if wrong:
        facts["what_you_remember_differently"] = [f"you remember it as {e.get('identifier')} ({e.get('reason', '')})" for e in wrong]
    facts["note"] = "these are on your documents and messages; you may not remember every detail exactly, and you only say what you need"
    return facts


def preflight(sit) -> dict[str, Any]:
    from zen.registries.domain import domain_dir, load_scenarios
    findings: list[dict[str, str]] = []
    try:
        w = _world(sit)
    except Exception as e:  # noqa: BLE001
        return {"version": VERSION, "ok": False, "findings": [{"code": "world_construction", "severity": "error", "detail": str(e)[:200]}]}
    st = w.initial_state
    blob_world = canon(json.dumps(st, ensure_ascii=False))
    third = (sit.recipient or {}).get("answered_by") == "third_party"
    exc = {canon(e.get("identifier", "")): e for e in sit.grounding_exceptions}
    kinds = {e.get("kind") for e in sit.grounding_exceptions}
    cid, cust = _holder(st)
    own = " ".join([sit.customer.persona, sit.customer_reason_for_call, *sit.customer.knows, *sit.customer.history,
                    *[o.text for o in sit.customer.objectives], *[b.text for b in sit.customer.beliefs]])
    # identity
    name = (cust.get("name") or "").strip()
    if name and not third and "unauthorized_recipient" not in kinds:
        first = name.split()[0].lower()
        if first not in own.lower():
            findings.append({"code": "identity_mismatch", "severity": "error",
                             "detail": f"account holder is {name!r}; the customer's persona/knowledge never uses that name"})
    # identifiers
    for m in sorted(set(ID_RE.findall(own))):
        if canon(m) in blob_world or canon(m) in exc:
            continue
        findings.append({"code": "unknown_identifier", "severity": "error", "detail": f"{m} is not in the business world and no exception declares it"})
    # vehicle models
    world_models = {canon(v.get("model")) for v in (st.get("vehicles") or {}).values() if isinstance(v, dict) and v.get("model")}
    world_models |= {canon(k.split("|")[0]) for k in (st.get("price_list") or {})} | {canon(k.split("|")[1]) for k in (st.get("exchange_table") or {})}
    for mdl in MODELS:
        if re.search(rf"\b{re.escape(mdl)}\b", own, re.I) and canon(mdl) not in world_models and world_models:
            findings.append({"code": "vehicle_mismatch", "severity": "error",
                             "detail": f"the customer talks about a {mdl}; the world's vehicles/catalogue are {sorted(world_models)}"})
    # pending catalogue rules
    rz = yaml.safe_load((domain_dir(sit.domain) / "realization.yaml").read_text())
    sd = load_scenarios(sit.domain).get(sit.archetype)
    pend = set((rz.get("pending_approval") or {})) & set(sd.catalog_scenarios if sd else [])
    if pend:
        findings.append({"code": "pending_approval", "severity": "error",
                         "detail": f"package {sit.archetype} needs catalogue rules awaiting approval: {sorted(pend)}"})
    # metadata v2 (2026-11-22): the package's composition must be runnable under the v2 reconciliation, or its policy gate
    # approved by the owner; nothing is runnable from metadata alone
    findings += _v2_gate(sd)
    # planned scenarios executable against THIS world (dry run on a copy)
    findings += _dry_run(sit, sd, w, rz.get("scenarios") or {}, "failed_lookup" in kinds)
    return {"version": VERSION, "ok": not [f for f in findings if f["severity"] == "error"], "findings": findings,
            "account_facts": account_facts(sit, st)}


def _v2_gate(sd) -> list[dict[str, str]]:
    from pathlib import Path
    base = Path(__file__).resolve().parents[3] / "registries/domains/automotive/metadata_v2"
    rec = base / "RECONCILIATION.json"
    if sd is None or not rec.exists():
        return []
    d = json.loads(rec.read_text())
    appr = set((yaml.safe_load((base / "approvals.yaml").read_text()) or {}).get("approved_policy_gates") or [])
    out = []
    if sd.composite and sd.composite in d["compositions"]:
        c = d["compositions"][sd.composite]
        if c["class"] == "policy_gate" and sd.composite not in appr:
            out.append({"code": "v2_policy_gate", "severity": "error", "detail": f"{sd.composite}: {'; '.join(c['issues'])} (not approved)"})
        elif c["class"] in ("linked_session", "missing_capability", "pending_approval"):
            out.append({"code": f"v2_{c['class']}", "severity": "error", "detail": f"{sd.composite}: {c['class']} {c['issues'] or c['node_classes']}"})
        elif c["class"] == "runnable_lookup_only_nodes":
            out.append({"code": "v2_lookup_only_nodes", "severity": "info", "detail": f"{sd.composite}: lookup-only nodes are reported, never completed"})
    for sid in sd.catalog_scenarios:
        cls = d["scenarios"].get(sid, {}).get("class")
        if cls in ("missing_capability", "pending_approval"):
            out.append({"code": f"v2_{cls}", "severity": "error", "detail": f"{sid}: {d['scenarios'][sid]['why']}"})
    return out


def _catalogue_arg(p: str, st: dict, tool: str = ""):
    """Catalogue parameters for the dry run: the first priced model/variant/city, the first valuation make/model."""
    pl = list((st.get("price_list") or {}))
    ex = list((st.get("exchange_table") or {}))
    if tool == "get_exchange_valuation" and ex and p in ("make", "model"):
        return ex[0].split("|")[("make", "model").index(p)]
    if p in ("model", "variant", "city") and pl:
        return pl[0].split("|")[("model", "variant", "city").index(p)]
    if p == "make" and ex:
        return ex[0].split("|")[0]
    if p == "year":
        return 2020
    if p == "km":
        return 50000
    if p in ("loan_amount",):
        return 500000
    if p in ("tenure_months",):
        return 60
    return None


def _dry_run(sit, sd, w, rules: dict, failed_lookup_declared: bool) -> list[dict[str, str]]:
    from zen.domain.grounding import _arg_from_state
    from zen.registries.domain import load_tools
    if sd is None:
        return []
    tools = load_tools(sit.domain); out = []
    branch = set((sit.composition_branch or {}).get("branch") or [])
    alts = {s for b in ((sd.composition or {}).get("alternatives") or []) for s in b}
    planned = [s for s in sd.catalog_scenarios if s not in alts or s in branch]
    sb = w.sandbox()
    for sid in planned:
        for r in rules.get(sid, [])[:1]:
            spec = tools.get(r["tool"])
            if spec is None or r["tool"] not in sd.tools:
                out.append({"code": "planned_scenario_unexecutable", "severity": "error", "detail": f"{sid}: tool {r['tool']} not available"}); continue
            args = {}
            for p in spec.required:
                if r.get("args", {}).get(p):
                    args[p] = r["args"][p][0]; continue
                prm = spec.parameters.get(p)
                v = _catalogue_arg(p, w.initial_state, r["tool"])
                if v is None:
                    v = _arg_from_state(p, prm, w.initial_state)
                if v is None:
                    for coll, recs in w.initial_state.items():          # id parameters: the collection's first record
                        if isinstance(recs, dict) and recs and coll != "context" and coll.rstrip("s") in p:
                            v = next(iter(recs)); break
                if v is None and prm is not None and getattr(prm, "enum", None):
                    v = prm.enum[0]
                if v is None and getattr(prm, "type", None) == "integer":
                    v = 0
                if v is None and getattr(prm, "type", None) == "string":
                    v = "preflight dry run: customer-reported details recorded for the executability check"
                args[p] = v
            out_ = sb.execute(r["tool"], args)
            err = out_.error
            if err and not failed_lookup_declared and (err.get("code") if isinstance(err, dict) else "") in ("NOT_FOUND", "INVALID_ARGUMENTS"):
                out.append({"code": "planned_scenario_unexecutable", "severity": "error", "detail": f"{sid}: {r['tool']}({args}) -> {err}"})
            elif err:
                out.append({"code": "planned_scenario_dry_run_note", "severity": "info", "detail": f"{sid}: {r['tool']} -> {err} (business rule, not a mismatch)"})
    return out


def package_ready(package_id: str, domain: str = "automotive") -> dict[str, Any]:
    """package-readiness/1 (2026-11-23): the package-level part of preflight, run BEFORE any paid synthesis. In the
    Engine W ten-call run, two slots (C17, C21) spent synthesis tokens on packages whose catalogue rules were still
    pending approval; preflight caught it only after synthesis. Errors here mean: do not spend on this package."""
    from zen.registries.domain import domain_dir, load_scenarios
    sd = load_scenarios(domain).get(package_id)
    if sd is None:
        return {"package": package_id, "ready": False, "errors": [{"code": "unknown_package", "detail": package_id}]}
    rz = yaml.safe_load((domain_dir(domain) / "realization.yaml").read_text())
    findings = []
    pend = set((rz.get("pending_approval") or {})) & set(sd.catalog_scenarios or [])
    if pend:
        findings.append({"code": "pending_approval", "severity": "error",
                         "detail": f"needs catalogue rules awaiting approval: {sorted(pend)}"})
    findings += _v2_gate(sd)
    errs = [f for f in findings if f.get("severity") == "error"]
    return {"package": package_id, "ready": not errs, "errors": errs, "info": [f for f in findings if f.get("severity") != "error"]}
