"""Behavioural contracts and tool-argument provenance for Method C runtime traces (behaviour-contracts/1, 2026-11-23).
Diagnostic only, run after the call; it never changes a trace, an eligibility decision or coverage.

Reuses the pure checks in zen.simulation.author_contracts (built for Method W) on turns rebuilt from the Method C runtime
events and signed receipts. There are no author annotations: decision points come from Method C's own records (the
intention ledger and designed channel phenomena), and argument provenance is derived from the exact agent-visible prefix.

The stages are kept distinct and never merged:
  designed        -> the situation's opportunity design (planned)
  stimulus        -> the designed stimulus reached the agent at an agent-visible decision point (opportunity_design)
  behaviour       -> the contract's checks hold at that decision point (or not_checkable / no_contract)
  qualified       -> an independently qualified, exported item exists at that decision point (frozen manifest)
A verified contract grants NO coverage: coverage still comes only from independent qualification.
"""
from __future__ import annotations

import json
import re
from types import SimpleNamespace
from typing import Any

from zen.simulation import author_contracts as AC

VERSION = "behaviour-contracts/1"
CONSEQUENTIAL_KEY = re.compile(r"id$|_id|registration|amount|price|value|payment|fee|emi|cost|budget|charge|discount|bonus|"
                               r"date|time|slot|phone|mobile|account|loan|tenure|km|year", re.I)


def trace_turns(rec: dict) -> tuple[list[dict], dict[int, Any], dict[str, int], dict[int, str]]:
    """Method C trace -> the turn list the contract checks expect, the replayed outcome per tool turn (from signed
    receipts, in order), a map from stt_final id to its customer turn, and each turn's first event id."""
    ev = (rec.get("trace") or {}).get("events") or []
    stt_by_src: dict[str, list[dict]] = {}
    for e in ev:
        if e["type"] == "stt_final" and e.get("source_event_id"):
            stt_by_src.setdefault(e["source_event_id"], []).append(e)
    # agent-visible results come from the trace (linked by tool_call_id); receipts supply only the commit flag, in order,
    # skipping world-event receipts (fault injections are receipts too and would otherwise misalign the mapping)
    receipts = [x for x in rec.get("receipts") or [] if "tool" in x and x.get("tool") != "__world_event__"]
    res_by_id = {e.get("tool_call_id"): e for e in ev if e["type"] in ("tool_result", "tool_error") and e.get("tool_call_id")}
    turns, outcomes, stt_turn, first = [], {}, {}, {}
    k = 0
    for e in ev:
        if e["type"] == "customer_speech" and (e.get("reference_text") or "").strip():
            stts = stt_by_src.get(e["id"], [])
            heard = " ".join((s.get("text") or "") for s in stts)
            t = {"speaker": "customer", "said": e["reference_text"], "mode": "reply" if stts else "silent"}
            if stts and AC._norm(heard) != AC._norm(e["reference_text"]):
                t["recognised"] = heard
            for s in stts:
                stt_turn[s["id"]] = len(turns)
            first[len(turns)] = e["id"]; turns.append(t)
        elif e["type"] == "agent_generated" and (e.get("raw_text") or "").replace("<end_call/>", "").strip():
            first[len(turns)] = e["id"]; turns.append({"speaker": "agent", "text": e["raw_text"].replace("<end_call/>", "").strip()})
        elif e["type"] == "tool_call":                              # incl. dial-time prefetch: its result is agent-visible
            x = receipts[k] if k < len(receipts) else None; k += 1
            r = res_by_id.get(e.get("tool_call_id"))
            if r is not None:
                pay = {"result": r.get("result")} if r["type"] == "tool_result" else {"error": r.get("error")}
                outcomes[len(turns)] = SimpleNamespace(result=r.get("result") if r["type"] == "tool_result" else None,
                                                       error=r.get("error"), committed=bool((x or {}).get("committed")),
                                                       schema_errors=[], payload=lambda p=pay: p)
            first[len(turns)] = e["id"]
            turns.append({"speaker": "agent_tool", "name": e.get("tool_name"), "arguments": e.get("arguments") or {}})
    return turns, outcomes, stt_turn, first


def provenance_class(key: str, value: Any, tier: str) -> str:
    """supported | derived | normalized | agent_generated | ambiguous | unsupported. Loose lexical overlap is never
    accepted as proof for a consequential value (identifier, amount, date and the like)."""
    consequential = bool(re.search(r"\d", str(value))) or bool(CONSEQUENTIAL_KEY.search(key or ""))
    if tier in ("cited", "visible_elsewhere", "spoken_digits"):
        return "supported"
    if tier in ("derived_value", "lookup_query_parameter", "derived_from_result", "composed_text"):
        return "derived"
    if tier == "agent_token":
        return "agent_generated"
    if tier == "schema_literal":
        return "normalized"
    if tier == "loose_match":
        return "ambiguous" if consequential else "normalized"
    if tier == "unverified":
        return "unsupported" if consequential else "ambiguous"
    return "unsupported"                                            # unverified_identifier


def provenance_report(rec: dict) -> dict:
    """Shadow-mode per-argument provenance for every in-call tool call (no rejection)."""
    turns, outcomes, _, first = trace_turns(rec)
    deployer = (rec.get("trace") or {}).get("agent_system_prompt", "")
    tools = (rec.get("trace") or {}).get("tools") or []
    rows = AC.provenance(turns, outcomes, deployer, tools)
    args = []
    for r in rows:
        for k, a in r["args"].items():
            args.append({"event": first.get(r["turn"]), "tool": r["tool"], "argument": k, "value": a["value"], "tier": a["tier"],
                         "class": provenance_class(k, a["value"], a["tier"])})
    counts: dict[str, int] = {}
    for a in args:
        counts[a["class"]] = counts.get(a["class"], 0) + 1
    return {"version": VERSION, "mode": "shadow", "arguments": args, "counts": counts,
            "unsupported": [a for a in args if a["class"] == "unsupported"], "ambiguous": [a for a in args if a["class"] == "ambiguous"]}


def stage_report(rec: dict, sit, exported: set[tuple[str, str]] | None = None) -> list[dict]:
    """Per designed opportunity: designed -> stimulus -> behaviour -> qualified (kept separate)."""
    from zen.simulation.opportunity_design import intention_ledger
    turns, outcomes, stt_turn, first = trace_turns(rec)
    prov = AC.provenance(turns, outcomes, (rec.get("trace") or {}).get("agent_system_prompt", ""), [])
    contracts = AC.contracts()
    ledger = {r["intention"]: r for r in intention_ledger(rec, sit)}
    ev = (rec.get("trace") or {}).get("events") or []
    phen = {x.get("design"): x for x in rec.get("runtime_decisions") or [] if x.get("kind") == "designed_phenomenon" and x.get("changed")}
    out = []
    for d in getattr(sit, "opportunity_designs", None) or []:
        sa = d.get("sub_axis"); row = {"design": d.get("id"), "sub_axis": sa, "mechanism": d.get("mechanism"),
                                       "designed": True, "stimulus": "not_located", "decision_point": None,
                                       "behaviour": None, "failed_checks": [], "qualified": False}
        dp_id = None
        if d.get("mechanism") in ("intention", "recipient"):
            lr = next((r for r in ledger.values() if r.get("sub_axis") == sa), None)
            if lr is None or not lr.get("acted"):
                row["stimulus"] = "customer never acted on it"
            elif not lr.get("reached_agent"):
                row["stimulus"] = lr.get("failed_at") or "did not reach the agent"
            else:
                dp_id = lr["decision_point"]
        elif d.get("mechanism") == "channel":
            x = phen.get(d.get("id"))
            if x is None:
                row["stimulus"] = "designed phenomenon did not change the recognised input"
            else:
                dp_id = next((e["id"] for e in ev if e["type"] == "stt_final" and e.get("source_event_id") == x.get("event")), None)
        else:
            row["stimulus"] = f"{d.get('mechanism')} design: no single designed stimulus event to locate"
        if dp_id:
            row["stimulus"], row["decision_point"] = "reached_agent", dp_id
            j = stt_turn.get(dp_id)
            dturn = next((i for i in range(j + 1, len(turns)) if turns[i]["speaker"] in ("agent", "agent_tool")), None) if j is not None else None
            if sa not in contracts:
                row["behaviour"] = "no_contract"
            elif dturn is None:
                row["behaviour"] = "no agent decision after the stimulus"
            elif "slot_value_in_cited_turn" in contracts[sa]["checks"]:
                row["behaviour"] = "not_checkable: the remembered value is customer-private and not marked in a Method C trace"
            else:
                res = AC.check_decision({"sub_axis": sa, "turn": dturn, "rests_on": [j]}, turns, outcomes, prov)
                row["behaviour"] = "verified" if res["realised"] else "not_verified"
                row["failed_checks"] = [k for k, v in res["checks"].items() if not v]
            row["qualified"] = bool(exported) and (dp_id, sa) in exported
        out.append(row)
    return out
