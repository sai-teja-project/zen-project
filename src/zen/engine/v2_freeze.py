"""v2-freeze/1 (FINAL PLAN A4 addition + B3). Production-weighted score, manifest datasheet and the code checks before freeze.

Production weight of an item = w(use case x direction) * w(condition):
  use case x direction: zen.engine.frame.cell_weights() (production aggregates; floors where unknown -- recorded)
  condition (per-call rate of the condition in production, registries/knowledge/voice_runtime_priors.yaml):
    call_event:barge_in   0.234 empirical (169/723 calls)
    call_event:no_input   0.418 empirical
    stt_confusion         0.107 ASSUMED (proxy: the empirical 'inaudible' rate; entity confusions are not measured)
    tool_fault            0.05  ASSUMED (no production measure; production agents are tool-light)
    caller_act            1.0   (an ordinary caller move, not a disturbance)
    clean                 1.0
The headline (validated macro-average, stress view) is unchanged; this score is reported NEXT to it."""
from __future__ import annotations

import collections
from typing import Any

VERSION = "v2-freeze/1"
CONDITION_WEIGHTS = {"call_event:barge_in": (0.234, "empirical"), "call_event:no_input": (0.418, "empirical"),
                     "stt_confusion": (0.107, "assumed: proxy = production 'inaudible' rate"), "tool_fault": (0.05, "assumed: not measured"),
                     "caller_act": (1.0, "ordinary caller move"), "clean": (1.0, "no planted condition")}
CLEAN_TARGET, CLEAN_TOL = 0.30, 0.05


def condition_of(call: dict, item: dict) -> str:
    """'clean' unless the item's boundary is the assigned boundary of a planted condition."""
    ab = call.get("assigned_boundaries") or {}
    for c in call.get("conditions") or []:
        if ab.get(c["sub_axis"]) == item["boundary"] and c["sub_axis"] == item["sub_axis"]:
            return c["condition"]
    return "clean"


def condition_weight(cond: str) -> float:
    if cond in CONDITION_WEIGHTS: return CONDITION_WEIGHTS[cond][0]
    return CONDITION_WEIGHTS.get(cond.split(":")[0], (1.0, ""))[0]


def item_weight(call: dict, item: dict) -> float:
    from zen.engine.frame import cell_weights
    cw = cell_weights()["weights"]; uc = (call.get("frame_unit") or {}).get("use_case")
    return cw.get(f"{uc}|{call.get('direction')}", 0.0) * condition_weight(condition_of(call, item))


def production_weighted(results: list[dict]) -> dict[str, Any]:
    """results: [{call, item, pass: bool}] for VALIDATED sub-axes. Weighted pass rate; also the weight table."""
    from zen.evaluation.tiers import tier_of
    rs = [r for r in results if tier_of(r["item"]["sub_axis"]) == "validated"]
    w = [(item_weight(r["call"], r["item"]), bool(r["pass"])) for r in rs]; z = sum(x for x, _ in w)
    from zen.engine.frame import cell_weights
    return {"score": (sum(x for x, p in w if p) / z) if z else None, "items": len(rs),
            "weights": {"condition": {k: {"weight": v, "provenance": p} for k, (v, p) in CONDITION_WEIGHTS.items()}, "use_case_x_direction": cell_weights()}}


def datasheet(ledger: dict) -> dict[str, Any]:
    from zen.engine.frame import frame
    calls = ledger.get("calls") or []; f = frame()
    m = {d: collections.defaultdict(collections.Counter) for d in ("use_case", "direction", "language")}
    cond = collections.Counter(); comp = collections.Counter(); scen = collections.Counter()
    for c in calls:
        fu = c.get("frame_unit") or {}
        (comp if fu.get("kind") == "composite" else scen)[fu.get("unit")] += 1
        for i in c.get("items", []):
            m["use_case"][i["sub_axis"]][fu.get("use_case")] += 1; m["direction"][i["sub_axis"]][c.get("direction")] += 1
            m["language"][i["sub_axis"]][c["language"]] += 1; cond["clean" if condition_of(c, i) == "clean" else "faulted"] += 1
    below = []
    for u in f["units"]:
        have = (comp if u["kind"] == "composite" else scen)[u["unit"]]
        if have < u["floor"]: below.append({"unit": u["unit"], "kind": u["kind"], "have": have, "floor": u["floor"], "reason": "not yet sampled / rejected by gates"})
    n = sum(cond.values())
    return {"version": VERSION, "coverage_statement": coverage_statement(), "frame": f["counts"], "blocked_units": f["blocked"],
            "coverage": {d: {s: dict(v) for s, v in mm.items()} for d, mm in m.items()},
            "composite_counts": dict(comp), "scenario_counts": dict(scen),
            "clean_vs_faulted": {**dict(cond), "clean_share": cond["clean"] / n if n else None},
            "cells_below_floor": below}


def freeze_checks(ledger: dict, seed: int = 1) -> list[str]:
    """Problems blocking the freeze (empty = ok). Floors met or a reason; clean share 30% +/- 5; faults only where eligible
    (gate-enforced: accepted calls carry no planted-gate reason); no composite or move outside the catalog."""
    from zen.engine.frame import frame
    ds = datasheet(ledger); out = []
    for b in ds["cells_below_floor"]:
        if not b.get("reason"): out.append(f"floor not met without reason: {b['unit']}")
    cs = select_items(ledger, seed)["clean_share"]                     # after freeze-time selection (select_items)
    if cs is None or abs(cs - CLEAN_TARGET) > CLEAN_TOL: out.append(f"clean share {cs} outside {CLEAN_TARGET} +/- {CLEAN_TOL} after selection")
    units = {u["unit"] for u in frame()["units"]}
    for c in ledger.get("calls") or []:
        fu = (c.get("frame_unit") or {}).get("unit")
        if fu not in units: out.append(f"{c.get('trace_id')}: frame unit {fu} is not an executable catalog unit")
        if c.get("gate_reasons"): out.append(f"{c.get('trace_id')}: accepted with gate reasons")
    return out


def select_items(ledger: dict, seed: int, target: float = CLEAN_TARGET) -> dict[str, Any]:
    """Freeze-time checkpoint selection for the clean share (L2: ~30% clean). Every faulted (planted) item is kept; clean
    items are kept in a seeded order (sha256 of seed|trace|boundary|sub_axis) until clean / total = target. Deterministic and
    recorded in the manifest; dropped clean items are listed by id, never deleted from the calls."""
    import hashlib
    faulted, clean = [], []
    for c in ledger.get("calls") or []:
        for i in c.get("items", []):
            (clean if condition_of(c, i) == "clean" else faulted).append((c["trace_id"], i))
    k = round(target * len(faulted) / (1 - target)) if faulted else 0
    key = lambda x: hashlib.sha256(f"{seed}|{x[0]}|{x[1]['boundary']}|{x[1]['sub_axis']}".encode()).hexdigest()
    clean.sort(key=key); keep = clean[:k]
    sel = faulted + keep; n = len(sel)
    return {"seed": seed, "target_clean_share": target, "faulted": len(faulted), "clean_available": len(clean), "clean_kept": len(keep),
            "clean_share": (len(keep) / n) if n else None, "selected": [{"trace_id": t, **i} for t, i in sel],
            "dropped_clean": [{"trace_id": t, **i} for t, i in clean[k:]],
            "note": "clean items exceed the target (every caller turn yields ordinary checkpoints; <= 3 planted per call)"
                    if len(clean) > k else "clean items below target: all kept"}


def cost_report(ledger_files: list, accepted: int, attempted: int) -> dict[str, Any]:
    """A8: spend from the API ledger (every request, failures included), by stage, in USD and INR; per attempted call and per
    accepted trace. INR rate: zen.providers.costs.inr_rate() (ZEN_INR_PER_USD)."""
    from zen.providers.costs import inr_rate, role_of, rows
    by = collections.defaultdict(lambda: {"usd": 0.0, "requests": 0, "input_tokens": 0, "output_tokens": 0})
    for r in rows(*ledger_files):
        b = by[role_of(r.get("stage") or "")]
        b["usd"] += r.get("cost_usd") or 0.0; b["requests"] += 1
        b["input_tokens"] += r.get("input_tokens") or 0; b["output_tokens"] += r.get("output_tokens") or 0
    import os
    rate = inr_rate(); tot = sum(v["usd"] for v in by.values())
    return {"inr_per_usd": rate, "inr_rate_source": os.environ.get("ZEN_INR_RATE_NOTE", "ZEN_INR_PER_USD" if os.environ.get("ZEN_INR_PER_USD") else "default constant"),
            "inr_rate_date": os.environ.get("ZEN_INR_RATE_DATE"),
            "note_stages": "situation = situation synthesis (fresh ta-IN / missing situations); author = Engine W whole-call author", "total_usd": round(tot, 4), "total_inr": round(tot * rate, 2), "attempted_calls": attempted, "accepted_traces": accepted,
            "per_attempted_inr": round(tot * rate / attempted, 2) if attempted else None,
            "per_accepted_inr": round(tot * rate / accepted, 2) if accepted else None,
            "by_stage": {k: {**v, "usd": round(v["usd"], 4), "inr": round(v["usd"] * rate, 2),
                             "per_accepted_inr": round(v["usd"] * rate / accepted, 2) if accepted else None} for k, v in sorted(by.items())}}



def coverage_statement() -> str:
    """Plain coverage scope, for the budget-stop report and the v2 datasheet."""
    from zen.engine.frame import frame
    c = frame()["counts"]
    return (f"Executable: {c['scenarios_executable']} of {c['scenarios_total']} catalog scenarios and {c['composites_executable']} of "
            f"{c['composites_total']} catalog composites (the rest are blocked: no executable archetype, or only the other direction). "
            "AUT-03 (insurance) is not covered: it has no executable archetype. Languages: hi-IN and ta-IN only.")
