"""v2_rescore (spend-guard/1): rescore stored v2 calls with the current gates. No-spend mode: any provider call raises.
Usage: v2_rescore.py <run_dir> <call glob, e.g. 'P50[67]-*'> <out name>"""
import os
os.environ["ZEN_NO_SPEND"] = "1"                    # set BEFORE any zen import
import json, glob, sys, collections
from types import SimpleNamespace
ARGS = sys.argv[1:]
sys.argv = [sys.argv[0], "--profile", "zen-v2-single"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import v2_run as R
out = os.path.expanduser(ARGS[0]); pat = ARGS[1] if len(ARGS) > 1 else "*"; name = ARGS[2] if len(ARGS) > 2 else "rescore.json"; res = {}
from zen.evaluation.tiers import tier_of
for f in sorted(glob.glob(out + f"/calls/{pat}.json")):
    d = json.load(open(f))
    planted = {x["customer_turn"] for x in d["side"].get("planted_applied") or []}     # stt-tags/1: only designed confusions keep the tag
    cturn = 0; stripped = 0; src_turn = {}
    for e in d["trace"]["events"]:
        if e["type"] in ("customer_speech", "no_input"): cturn += 1; src_turn[e["id"]] = cturn
    for e in d["trace"]["events"]:
        if e["type"] == "stt_final" and e.get("stt_errors") and src_turn.get(e.get("source_event_id")) not in planted:
            stripped += 1; e["stt_errors"] = []
    from zen.simulation.world_check import plate_issues
    region = plate_issues(d["trace"]["initial_state"])
    # Round B: re-run the A2 tool-argument check with the current validator (grounding now includes the agent-visible prompt/screen)
    from zen.validation.validators import check_tool_args_dialogue, ValidationReport
    from zen.schemas.trace import Trace as _T
    _t = _T.model_validate(d["trace"]); _r = ValidationReport(trace_id=_t.trace_id); check_tool_args_dialogue(_t, _r)
    v = d["validation"]; v["errors"] = [c for c in v.get("errors") or [] if c != "tool_arg_unsupported"]
    v["issues"] = [x for x in v.get("issues") or [] if x.get("code") != "tool_arg_unsupported"]
    new = [x for x in _r.errors if getattr(x, "code", None) == "tool_arg_unsupported"]
    if new:
        v["errors"].append("tool_arg_unsupported"); v["issues"] += [x if isinstance(x, dict) else {"code": x.code, "message": getattr(x, "message", getattr(x, "msg", "")), "event_id": getattr(x, "eid", getattr(x, "event_id", None))} for x in new]
    rec = SimpleNamespace(trace=d["trace"], validation=d["validation"], runtime_decisions=d.get("runtime_decisions") or d["side"].get("runtime_decisions") or [],
                          ended_by=d["trace"].get("ended_by") or d["side"].get("ended_by"),
                          replay={"replay_verified": "replay" not in d["gates"], "problems": d["gates"].get("replay") or []})   # replay is not re-runnable from the stored call
    g, t, rd, located, items = R.all_gates(rec, d["side"], d["plan"])
    dropped = R.drop_unrealised(g, d["plan"])                                    # plant-drop/1: an unfit/unrealised plant is dropped, the call kept
    if region: g["region"] = region
    if d["side"].get("audit_failures"): g["audit"] = [x for v in d["side"]["audit_failures"].values() for x in v]   # the stored blocking audit stands
    res[d["plan"]["plan_id"]] = {"before": sorted(d["gates"]), "after": {k: [str(x) for x in v] for k, v in g.items()},
                                 "stripped_tags": stripped, "dropped_plants": dropped, "items": [x["sub_axis_id"] for x in items if tier_of(x["sub_axis_id"]) != "out"]}
json.dump(res, open(out + "/" + name, "w"), ensure_ascii=False, indent=1)
acc = [k for k, v in res.items() if not v["after"]]
print("accepted", len(acc), "/", len(res), "| was", sum(1 for v in res.values() if not v["before"]))
print("changed:", {k: (v["before"], sorted(v["after"])) for k, v in res.items() if bool(v["before"]) != bool(v["after"])})
c = collections.Counter(s for k in acc for s in res[k]["items"]); print("items in accepted", sum(c.values()), dict(sorted(c.items())))
