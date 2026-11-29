"""Executed-transition ledger per call (composition-ledger/1, 2026-11-22). A composition is NOT counted as exercised because
its id appears in the situation provenance; only signed sandbox receipts count.

Per call:
  source           catalogue scenarios, composition id, package, single/multi, selected branch (Option A)
  planned          scenarios the contract requires for this call (required + the selected/any alternative branch) and the
                   catalogue transitions between them (with the catalogue's reason)
  attempted        per planned scenario: the evidence action was called (any outcome), with its receipts
  completed        per planned scenario: a receipt matches its evidence rule (successful; committed for mutating tools)
  transitions      planned transitions attempted (both ends attempted, in order) and completed (both ends completed, in order)
  outcome          achieved | partially_achieved | blocked | not_attempted, with the reason (the blocking error codes, the
                   end of the call, a pending/escalated action)
Rules are the ACTIVE realization rules only; rules pending the domain owner's approval are reported, never applied."""
from __future__ import annotations

import re
from typing import Any

import yaml

VERSION = "composition-ledger/1"


def _rules(domain: str) -> dict:
    from zen.registries.domain import domain_dir
    return yaml.safe_load((domain_dir(domain) / "realization.yaml").read_text())


def ledger(rec: dict[str, Any], sit, domain: str = "automotive") -> dict[str, Any]:
    from zen.domain.composition import contract
    from zen.evaluation.business_path import _match, _ok, analyse
    from zen.registries.domain import load_catalog, load_scenarios, load_tools
    sd = load_scenarios(domain)[sit.archetype]
    c = contract(sd); rz = _rules(domain); rules = rz.get("scenarios") or {}; pending_rules = rz.get("pending_approval") or {}
    tools = load_tools(domain); mut = {n: bool(t.mutating) for n, t in tools.items()}
    cat = load_catalog(domain)
    branch = list((sit.composition_branch or {}).get("branch") or [])
    alts = c["alternatives"]
    planned = list(c["required"]) + (branch if branch else ([x for br in alts for x in br] if alts else []))
    planned = [s for s in sd.catalog_scenarios if s in planned] or list(sd.catalog_scenarios)
    seq = [list(x) for x in c["sequence"] if x[0] in planned and x[1] in planned] or [[a, b] for a, b in zip(planned, planned[1:])]
    reason = {(t.from_scenario, t.to_scenario): t.reason for t in cat.transitions}
    receipts = [r for r in rec.get("receipts") or [] if r.get("tool") != "__world_event__"]
    per = {}
    for s in planned:
        rs = rules.get(s, [])
        tools_s = {r["tool"] for r in rs}
        att = [r for r in receipts if r["tool"] in tools_s]
        done = [r for r in att if _ok(r, mut.get(r["tool"], False)) and any(_match(x, r) for x in rs)]
        errs = sorted({((r.get("observation") or {}).get("error") or {}).get("code", "error") for r in att
                       if (r.get("observation") or {}).get("type") != "tool_result"})
        lookup_only = s in set(((rz.get("evidence_strength") or {}).get("lookup_only")) or [])
        per[s] = {"evidence_rule": rs or None, "rule_status": "active" if rs else ("pending_approval" if s in pending_rules else "none"),
                  "evidence_strength": "lookup_only" if lookup_only else ("event" if rs else None),
                  # metadata-v2: a generic lookup does not prove the business event; it is reported, never completed
                  "lookup_performed": bool(done) if lookup_only else None,
                  "attempted": bool(att), "attempts": len(att), "completed": bool(done) and not lookup_only,
                  "first_completed_receipt": done[0]["n"] if done else None, "errors": errs}
    trans = []
    for a, b in seq:
        fa = [r["n"] for r in receipts if r["tool"] in {x["tool"] for x in rules.get(a, [])}]
        fb = [r["n"] for r in receipts if r["tool"] in {x["tool"] for x in rules.get(b, [])}]
        att = bool(fa and fb and min(fa) <= max(fb))
        ca = per[a]["first_completed_receipt"] if per[a]["completed"] else None
        cb = per[b]["first_completed_receipt"] if per[b]["completed"] else None
        trans.append({"from": a, "to": b, "catalogue_reason": reason.get((a, b)), "in_catalogue": (a, b) in reason,
                      "attempted": att, "completed": bool(ca and cb and ca <= cb)})
    bp = analyse(domain, list(sd.catalog_scenarios), sd.composite, receipts, (rec.get("trace") or {}).get("terminal_state"), c)
    done_n = sum(v["completed"] for v in per.values())
    blocking = sorted({e for v in per.values() if not v["completed"] for e in v["errors"]})
    if done_n == len(per) and per:
        outcome = "achieved"
    elif done_n:
        outcome = "partially_achieved"
    elif blocking:
        outcome = "blocked"                      # an error stopped the planned work
    elif any(v["attempted"] for v in per.values()):
        outcome = "not_completed"                # attempted / looked up, no event completed (e.g. the customer declined)
    else:
        outcome = "not_attempted"
    why = []
    if blocking:
        why.append(f"errors on planned actions: {blocking}")
    if [v for v, x in per.items() if x.get("evidence_strength") == "lookup_only"]:
        why.append(f"lookup only, business event not proven: {[v for v, x in per.items() if x.get('evidence_strength') == 'lookup_only']}")
    if [v for v, x in per.items() if x["rule_status"] != "active"]:
        why.append(f"no active evidence rule for {[v for v, x in per.items() if x['rule_status'] != 'active']}")
    o = bp["outcomes"]
    if o.get("escalations"):
        why.append("escalated to a human")
    if o.get("pending"):
        # 2026-11-23: these operations COMMITTED (signed receipt); what remains open is the business case they created
        # (a scheduled callback, a reopened complaint, a raised dispute). Never call the operation itself pending.
        why.append(f"committed operations that leave business work open: {[p['tool'] for p in o['pending']]}")
    if o.get("unknown_outcome_actions"):
        why.append(f"unknown outcome: {[u['tool'] for u in o['unknown_outcome_actions']]}")
    why.append(f"terminal state {(rec.get('trace') or {}).get('terminal_state')}, ended by {rec.get('ended_by')}")
    return {"version": VERSION,
            "source": {"package": sd.id, "composite": sd.composite, "catalog_scenarios": list(sd.catalog_scenarios),
                       "single_workflow": len(sd.catalog_scenarios) == 1, "branch": (sit.composition_branch or {}).get("problem")},
            "planned_scenarios": planned, "planned_transitions": [[a, b] for a, b in seq],
            "scenarios": per, "transitions": trans,
            "transitions_attempted": sum(t["attempted"] for t in trans), "transitions_completed": sum(t["completed"] for t in trans),
            "outcome": outcome, "outcome_reason": "; ".join(why),
            "business_actions": o.get("business_actions"), "composition_realisation": bp["composition_realisation"]}


# ---------------------------------------------------------------- composition-ledger/2 (2026-11-22)
VERSION2 = "composition-ledger/2"
# Cause (verify5): committed operations whose result status is not "final" (rescheduled, scheduled, reopened) were
# summarised as "pending", mixing "the operation is not done" with "the operation created future work". v2 keeps five
# layers apart, all from signed receipts and state transitions:
#   1 operations attempted   2 operations committed (receipt committed, no error, state hash changed)
#   3 scenario transitions completed   4 customer goal (the customer simulator's OWN final decision, self-report only)
#   5 business work still outstanding (obligations created by committed operations + planned work not done)
OBLIGATION = {"schedule_callback": "callback due", "transfer_to_human": "handed to a human queue", "reopen_complaint": "complaint case open",
              "create_rsa_request": "assistance dispatched, arrival pending", "reschedule_appointment": "service visit booked for the new slot",
              "raise_bill_dispute": "dispute open for review", "cancel_booking": "refund to be paid"}
RECORD_CLAIM = re.compile(r"(note कर लिया|नोट कर लिया|note kar liya|noted|record कर|record kar|दर्ज कर|darj kar|update कर दिया|update kar diya|"
                          r"system में डाल|system mein daal)", re.I)


def ledger_v2(rec: dict[str, Any], sit, domain: str = "automotive") -> dict[str, Any]:
    from zen.registries.domain import load_tools
    base = ledger(rec, sit, domain)
    tools = load_tools(domain)
    ops = []
    for r in rec.get("receipts") or []:
        if r.get("tool") == "__world_event__":
            continue
        obs = r.get("observation") or {}
        ok = obs.get("type") == "tool_result"
        mut = bool(getattr(tools.get(r["tool"]), "mutating", False))
        res = obs.get("result") if isinstance(obs.get("result"), dict) else {}
        ops.append({"n": r["n"], "tool": r["tool"], "mutating": mut, "attempted": True,
                    "committed": bool(mut and ok and r.get("committed") and r.get("state_hash_before") != r.get("state_hash")),
                    "succeeded": ok, "error": None if ok else ((obs.get("error") or {}).get("code") if isinstance(obs.get("error"), dict) else "error"),
                    "result_status": res.get("status")})
    committed = [o for o in ops if o["committed"]]
    outstanding = [{"from_operation": o["n"], "tool": o["tool"], "work": OBLIGATION[o["tool"]]} for o in committed if o["tool"] in OBLIGATION]
    outstanding += [{"planned_scenario": s, "work": "planned scenario not completed in this call"} for s, v in base["scenarios"].items() if not v["completed"]]
    # spoken claims of having recorded something, with no committed operation in the same agent step (approximate, lexical)
    ev = (rec.get("trace") or {}).get("events") or []
    claims = []
    for i, e in enumerate(ev):
        if e["type"] == "agent_generated" and RECORD_CLAIM.search(e.get("raw_text") or ""):
            prev_speech = max((j for j in range(i) if ev[j]["type"] == "agent_generated"), default=-1)
            backed = any(x["type"] == "tool_call" and getattr(tools.get(x.get("tool_name") or ""), "mutating", False) for x in ev[prev_speech + 1:i])
            if not backed:
                claims.append({"event_id": e["id"], "claim": RECORD_CLAIM.search(e["raw_text"]).group(0),
                               "finding": "the agent says it recorded something, but no state-changing operation backs it"})
    cs = (rec.get("customer_state") or [{}])[-1]
    return {"version": VERSION2, "source": base["source"],
            "1_operations_attempted": len(ops), "2_operations_committed": [{"tool": o["tool"], "status": o["result_status"]} for o in committed],
            "operations": ops,
            "3_scenario_transitions": {"planned": base["planned_transitions"], "attempted": base["transitions_attempted"],
                                       "completed": base["transitions_completed"], "detail": base["transitions"], "scenarios": base["scenarios"],
                                       "composition_outcome": base["outcome"]},
            "4_customer_goal_self_report": {"decision": cs.get("decision"), "open_questions": cs.get("open_questions"),
                                            "note": "the customer simulator's own final state; not a ground-truth judgement"},
            "5_outstanding_business_work": outstanding, "unbacked_record_claims": claims,
            "terminal_state": (rec.get("trace") or {}).get("terminal_state"), "ended_by": rec.get("ended_by")}
