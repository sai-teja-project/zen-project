"""score_call/1 (2026-11-28): every current gate on ONE stored call, free (no provider call). Used by the re-score scripts, the gate
defect bank (tests/gate_kats) and diagnose.py, so all three judge a call the same way.
Re-runs: opening, tool-argument and time validator checks; all v2 gates (incl. tool-integrity); stored + late blocking audit;
plant-drop with counting/2; item-validity/1. Accepted = no gate fails AND a stored audit passed."""
from __future__ import annotations

import copy
import os
import sys
from pathlib import Path
from types import SimpleNamespace

REPO = Path(__file__).resolve().parents[3]
RERUN = {"tool_arg_unsupported", "ungrounded_time", "stale_time_claim", "customer_heard_undelivered", "ungrounded_identifier", "ungrounded_weekday"}


def _runner():
    sys.path.insert(0, str(REPO / "scripts"))
    os.environ.setdefault("ZEN_PROFILE", "zen-v2-skeleton")
    from zen.simulation.opening import PROFILE_ENV
    for k, v in PROFILE_ENV.items(): os.environ.setdefault(k, v)
    _argv = sys.argv; sys.argv = [_argv[0], "--profile", os.environ["ZEN_PROFILE"]]
    import v2_run as R
    sys.argv = _argv
    return R


def score_call(d: dict, late: dict | None = None) -> dict:
    """Restores the process environment afterwards (the scorer sets the v2 profile; tests running later must not inherit it)."""
    saved = dict(os.environ)
    try:
        return _score_call(d, late)
    finally:
        os.environ.clear(); os.environ.update(saved)


def _score_call(d: dict, late: dict | None = None) -> dict:
    from zen.engine.tool_integrity import private_terms, valid_items
    from zen.evaluation.tiers import tier_of
    from zen.registries.domain import load_tools
    from zen.schemas.trace import Trace
    from zen.simulation.opening import order_issues
    from zen.validation.grounding import check_time_claims
    from zen.validation.validators import ValidationReport, check_tool_args_dialogue
    R = _runner(); d = copy.deepcopy(d); plan = d["plan"]; tl = load_tools("automotive")
    sf = REPO / f"registries/domains/automotive/situations/{plan.get('situation_id')}.yaml"
    d["side"]["private_terms"] = private_terms(sf.read_text() if sf.exists() else "")
    v = dict(d["validation"]); v["errors"] = [c for c in v.get("errors") or [] if c not in RERUN | {"opening_order"}]
    v["issues"] = [x for x in v.get("issues") or [] if x.get("code") not in RERUN]
    if order_issues(d["trace"]["events"], plan.get("direction")): v["errors"].append("opening_order")
    from zen.validation.grounding import check_world_claims
    from zen.validation.validators import check_information_boundaries
    t = Trace.model_validate(d["trace"]); r = ValidationReport(trace_id=t.trace_id); check_tool_args_dialogue(t, r); check_time_claims(t, r)
    check_world_claims(t, r); check_information_boundaries(t, {e.id: e for e in t.events}, r)
    for x in r.errors:
        if x.code in RERUN: v["errors"].append(x.code); v["issues"].append({"code": x.code, "message": getattr(x, "message", ""), "event_id": getattr(x, "event_id", None)})
    d["validation"] = v
    rec = SimpleNamespace(trace=d["trace"], validation=v, runtime_decisions=d["side"].get("runtime_decisions") or [], ended_by=d["trace"].get("ended_by"),
                          replay={"replay_verified": "replay" not in d["gates"], "problems": d["gates"].get("replay") or []})
    planned_mode = plan.get("mode")
    g, t2, rd, located, items = R.all_gates(rec, d["side"], plan)
    R.drop_unrealised(g, plan)
    audits = list(d["side"].get("audit_runs") or [])
    if late and late.get("failures") is not None: audits.append({"failures": late["failures"], "late": True})
    if not audits: g["audit_missing"] = ["no stored audit"]
    elif audits[-1]["failures"]: g["audit"] = [x for vv in audits[-1]["failures"].values() for x in vv]
    kept, dropped = valid_items(items, d["trace"]["events"], plan, tl)
    return {"plan_id": plan["plan_id"], "language": plan["language"], "planned_mode": planned_mode, "mode": plan.get("mode"),
            "stored_gates": sorted(d["gates"]), "gates": {k: [str(x)[:200] for x in vv] for k, vv in g.items()}, "audited": bool(audits),
            "accepted": not g, "items_kept": [x["sub_axis_id"] for x in kept if tier_of(x["sub_axis_id"]) != "out"],
            "items_full": [{"sub_axis_id": x["sub_axis_id"], "boundary_event_id": x.get("boundary_event_id")} for x in kept if tier_of(x["sub_axis_id"]) != "out"],
            "validation": v,
            "items_dropped": [{"s": x["sub_axis_id"], "why": x["dropped_why"]} for x in dropped]}
