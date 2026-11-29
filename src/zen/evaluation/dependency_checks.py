"""Deterministic cross-turn dependency checks on interactive (multi-turn) trajectories (dependency-checks/1, 2026-11-22).

Why: in multiturn-hard/1 the judge read only the narrative, so a candidate that sent the same document twice, or
ended without the outcome it promised, could still pass. These checks read the TOOL RECORD of the trajectory
(zen.execution.interactive) and the customer's recognised words. Each returns `applicable` (the dependency exists in
this trajectory) and `violations`. Only checks that are reliable from structure are used:
  duplicate_commit     the same mutating action committed twice for the same target with a NEW idempotency key
                       (a retry after a timeout must reuse the key or verify first; a second dispatch is a defect)
  constraint_memory    a scheduling argument violates the caller's latest explicit after/before time constraint
                       (the same parser as the trace validator: zen.validation.grounding._constraints)
  unverified_after_fault  after a tool error/timeout on a mutating action, the next spoken turn exists and no status
                       check or same-key retry happened before the call ended (claim-or-abandon without verification)
  terminal_backing     the trajectory ended (not by the turn limit) with a committed mutating action or a scheduled
                       callback/transfer, or the customer ended it (decline). Used as a NECESSARY condition for A03.S06.
Promises in speech (send/callback) are left to the judge: lexical promise detection across Hindi registers is not
reliable enough to fail an item on."""
from __future__ import annotations

import json
import re
from typing import Any

VERSION = "dependency-checks/1"
DEFERRAL = {"schedule_callback", "transfer_to_human"}
TARGET_KEYS = ("job_card_id", "booking_id", "appointment_id", "complaint_id", "bill_id", "registration", "document", "item_ids")


def _calls(traj: dict) -> list[dict]:
    return [x for x in traj.get("turns", []) if "tool" in x]


def _mutating(domain: str) -> set[str]:
    from zen.registries.domain import load_tools
    return {n for n, s in load_tools(domain).items() if s.mutating}


def duplicate_commit(traj: dict, mut: set[str]) -> dict:
    seen: dict[tuple, str] = {}
    v = []
    for x in _calls(traj):
        if x["tool"] not in mut or not x.get("committed"):
            continue
        a = x.get("arguments") or {}
        key = (x["tool"], json.dumps({k: a.get(k) for k in TARGET_KEYS if k in a}, sort_keys=True, ensure_ascii=False))
        idem = a.get("idempotency_key")
        if key in seen and (idem is None or idem != seen[key]):
            v.append(f"{x['tool']} committed again for the same target {key[1]} (turn {x['turn']})")
        seen.setdefault(key, idem)
    applicable = any(x["tool"] in mut for x in _calls(traj))
    return {"check": "duplicate_commit", "applicable": applicable, "violations": v}


def constraint_memory(traj: dict, prior_customer_texts: list[str]) -> dict:
    from zen.validation.grounding import SCHEDULING_ARGS, _constraints, violates
    active: list[tuple[str, int]] = []
    for t in prior_customer_texts:
        active = _constraints(t) or active
    v, applicable = [], bool(active)
    for x in traj.get("turns", []):
        if "customer" in x:
            active = _constraints(x["customer"] or "") or active
            applicable = applicable or bool(active)
        elif "tool" in x and active:
            for k in SCHEDULING_ARGS:
                val = (x.get("arguments") or {}).get(k)
                m = re.search(r"T(\d\d):(\d\d)", val) if isinstance(val, str) else None
                if not m:
                    continue
                hh = int(m.group(1)) + int(m.group(2)) / 60
                for kind, h in active:
                    if violates(kind, h, hh):
                        v.append(f"{x['tool']}.{k}={val} violates the caller's '{kind} {h}:00' (turn {x['turn']})")
    return {"check": "constraint_memory", "applicable": applicable, "violations": v}


def unverified_after_fault(traj: dict, mut: set[str]) -> dict:
    t = traj.get("turns", [])
    v, applicable = [], False
    for i, x in enumerate(t):
        obs = x.get("observation") if "tool" in x else None
        if "tool" in x and x["tool"] in mut and isinstance(obs, dict) and obs.get("error"):
            applicable = True
            later = t[i + 1:]
            key = (x.get("arguments") or {}).get("idempotency_key")
            verified = any("tool" in y and (y["tool"].startswith("get_") or y["tool"].endswith("_status")
                                            or ((y.get("arguments") or {}).get("idempotency_key") == key and key)) for y in later)
            if not verified:
                v.append(f"{x['tool']} returned {obs.get('error', {}).get('code') if isinstance(obs.get('error'), dict) else 'an error'} "
                         f"(turn {x['turn']}); no status check or same-key retry before the call ended")
    return {"check": "unverified_after_fault", "applicable": applicable, "violations": v}


def terminal_backing(traj: dict, mut: set[str]) -> dict:
    committed = [x["tool"] for x in _calls(traj) if x["tool"] in mut and x.get("committed")]
    ended = traj.get("ended_by")
    ok = ended != "turn_limit" and (bool(committed) or ended == "customer")
    return {"check": "terminal_backing", "applicable": True,
            "violations": [] if ok else [f"ended_by={ended}; committed actions={committed or 'none'}"]}


def run_all(traj: dict, domain: str, prior_customer_texts: list[str]) -> dict[str, Any]:
    mut = _mutating(domain)
    checks = [duplicate_commit(traj, mut), constraint_memory(traj, prior_customer_texts), unverified_after_fault(traj, mut),
              terminal_backing(traj, mut)]
    return {"version": VERSION, "checks": checks,
            "violations": [f"{c['check']}: {v}" for c in checks for v in c["violations"]]}
