"""Rescore a stored v2 batch with the CURRENT gates (no model calls, no spend). The stored traces were generated before the fixes,
so this measures what the gates now say about them; it does not apply generator fixes (precomputed results, ids, repairs),
which only act at generation time. Spec-rule lines are added to the zen prompt as the generator now does (spec-lines/1).
Usage: rescore_batch.py <batch_dir>"""
import collections, json, os, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
from zen.simulation.opening import PROFILE_ENV
os.environ.update({"ZEN_PROFILE": "zen-v2", **PROFILE_ENV})
from types import SimpleNamespace
from zen.engine.spec_lines import block
from zen.engine.v2_gates import gate, spec_rule_issues
from zen.evaluation import designed_items as DI
from zen.evaluation.discovery import candidates
from zen.evaluation.tiers import tier_of
from zen.schemas.trace import Trace
from zen.simulation.engine import COACHING_MARKER
from zen.simulation.situation import Situation, build
from zen.validation.validators import validate_trace

out = Path(sys.argv[1]); sits = {}
for f in (out / "situation_cache").glob("*.json"):
    r = json.loads(f.read_text())["record"]; sits[r["situation"]["id"]] = r["situation"]
rows = []; per_gate = collections.Counter(); per_gate_now = collections.Counter()
for f in sorted((out / "calls").glob("*.json")):
    d = json.loads(f.read_text()); tr = d["trace"]; plan = d["plan"]
    zen, _, rest = tr["agent_system_prompt"].partition(COACHING_MARKER)
    if "RULES FOR THIS DESK" not in zen:
        tr = {**tr, "agent_system_prompt": zen + block(list(tr.get("tools") or [])) + (COACHING_MARKER + rest if rest else "")}
    t = Trace.model_validate(tr); sid = tr["family_id"].removeprefix("SIT-")
    if sid not in sits:
        rows.append({"plan_id": plan["plan_id"], "status": "no stored situation"}); continue
    w = build(Situation.model_validate(sits[sid])); rep = validate_trace(t, w)
    val = {"errors": sorted({e.code for e in rep.errors}), "issues": [{"code": e.code, "event_id": e.event_id, "message": e.message[:160]} for e in rep.errors]}
    rec = SimpleNamespace(validation=val, replay=d.get("validation", {}) and {"replay_verified": not d["gates"].get("replay")} or {"replay_verified": True}, trace=tr)
    rd = {"trace": tr, "runtime_decisions": [], "ended_by": None}; located = DI.locate(rd, t, candidates(t))
    side = {k: v for k, v in (d.get("side") or {}).items()}
    from zen.engine.exposure import build as _xb, due_possible, screen_of
    steps = _xb()["archetypes"].get(plan["archetype"], {}).get("steps", []); scr = screen_of(tr["agent_system_prompt"])
    plan_now = {**plan, "conditions": [c for c in plan.get("conditions") or []
                                       if any(x["sub_axis"] == c["sub_axis"] and x["condition"] == c["condition"] for x in steps)
                                       and not (c["condition"] == "caller_act:gives_key" and not any(due_possible(x["step"].split(":", 1)[1], screen_text=scr)
                                                for x in steps if x["sub_axis"] == "A05.S02"))]}
    dropped = [c["condition"] for c in plan.get("conditions") or [] if c not in plan_now["conditions"]]
    g_now = gate(rec, side, plan_now, located)
    g = gate(rec, side, plan, located)
    miss = spec_rule_issues(tr, [x for x in DI.derive(rd, t) if tier_of(x["sub_axis_id"]) != "out"])
    if miss: g["spec_rule_mismatch"] = miss; g_now["spec_rule_mismatch"] = miss
    for k in g: per_gate[k] += 1
    for k in g_now: per_gate_now[k] += 1
    rows.append({"plan_id": plan["plan_id"], "accepted": not g, "gates": {k: v[:2] for k, v in g.items()},
                 "accepted_current_planner": not g_now, "conditions_current_planner_would_not_plant": dropped})
acc = sum(1 for r in rows if r.get("accepted"))
acc_now = sum(1 for r in rows if r.get("accepted_current_planner"))
res = {"calls": len(rows), "accepted_current_planner": acc_now, "rejections_by_gate_current_planner": dict(per_gate_now), "accepted": acc, "acceptance": round(acc / len(rows), 3) if rows else None, "rejections_by_gate": dict(per_gate), "rows": rows}
(out / "RESCORE.json").write_text(json.dumps(res, indent=1, ensure_ascii=False)); print(json.dumps(res, indent=1, ensure_ascii=False))
