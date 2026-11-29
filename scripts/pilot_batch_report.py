"""Per-batch pilot report: validation, targets, logic review, discovery (with exclusion of opportunities whose expected
behaviour would come from a flagged reference-agent defect), outcomes and tokens."""
import json, sys
from pathlib import Path
from zen.evaluation.targets import check
from zen.generation.generator import extract_json
from zen.schemas.trace import Trace
from zen.storage.store import Dataset, read_jsonl
b = sys.argv[1]; ids = set(json.load(open(f"data/experiments/pilot/batch{b}.json"))["configs"]); tokens = json.load(open(f"data/experiments/pilot/batch{b}_tokens.json"))
cf = {c["config_id"]: c for c in read_jsonl(Dataset("exp8-pilot").configs)}
rep = {json.loads(l)["trace_id"]: json.loads(l) for l in open("data/datasets/exp8-pilot/validation_reports.jsonl")}
L = {c["trace_id"]: c for c in extract_json(open(f"data/handoff/pilot-logic/B{b}.response.json").read())["calls"]}
D = {x["trace_id"]: x for x in json.load(open(f"data/experiments/pilot/discovery_b{b}.json"))}
rows, excl = [], []
for t in read_jsonl(Dataset("exp8-pilot").raw, Trace):
    if t.provenance.config_id not in ids:
        continue
    c = cf[t.provenance.config_id]; r = rep[t.trace_id]; lr = L.get(t.trace_id, {}); d = D.get(t.trace_id, {})
    bad_agent = {f["event_id"] for f in lr.get("findings", []) if f["kind"] == "defect" and f["speaker"] == "agent"}
    order = [e.id for e in t.events]
    def next_agent(bid):  # the reference action that follows a boundary
        i = order.index(bid) if bid in order else -1
        return next((e.id for e in t.events[i + 1:] if e.type in ("agent_generated", "tool_call")), None)
    ver = d.get("verified", [])
    kept = [v for v in ver if next_agent(v["boundary_event_id"]) not in bad_agent]
    excl += [(t.trace_id, v["boundary_event_id"], v["sub_axis_id"]) for v in ver if v not in kept]
    tg = [check(t, tv, {v["sub_axis_id"] for v in kept}) for tv in c.get("target_variants") or []]
    rows.append({"trace_id": t.trace_id, "config_id": c["config_id"], "language": t.language, "mode": t.mode, "scenario": t.scenario_id,
                 "outcome": t.terminal_state, "tools": [e.tool_name for e in t.events if e.type == "tool_call"],
                 "accepted": not r["errors"], "errors": [e["code"] for e in r["errors"]], "warnings": [w["code"] for w in r["warnings"]],
                 "authoritative_violations": sum(e["code"] == "authoritative_observation_violated" for e in r["errors"]),
                 "targets": [{"target": x["target"], "status": x["status"], "evidence": x["evidence"][:2]} for x in tg],
                 "logic": lr.get("overall"), "logic_findings": [(f["event_id"], f["speaker"], f["category"], f["kind"]) for f in lr.get("findings", [])],
                 "opps_proposed": len(d.get("proposed", [])), "opps_verified": len(ver), "opps_kept": len(kept),
                 "sub_axes": sorted({v["sub_axis_id"] for v in kept})})
acc = sum(r["accepted"] for r in rows); tr = [x for r in rows for x in r["targets"]]; real = sum(x["status"] == "realised" for x in tr)
kept = sum(r["opps_kept"] for r in rows); tot = sum(tokens.values())
summary = {"batch": b, "configured": len(ids), "attempts": len(rows), "accepted": acc, "authoritative_violations": sum(r["authoritative_violations"] for r in rows),
           "targets_realised": f"{real}/{len(tr)}", "logic": {k: sum(r["logic"] == k for r in rows) for k in ("natural", "minor_issues", "logic_defects")},
           "opportunities": {"proposed": sum(r["opps_proposed"] for r in rows), "verified": sum(r["opps_verified"] for r in rows), "kept_after_reference_defect_exclusion": kept},
           "excluded_opportunities": excl, "tokens": tokens, "tokens_total": tot,
           "per_attempted_call": round(tot / max(1, len(rows))), "per_accepted_trace": round(tot / max(1, acc)),
           "per_realised_target": round(tot / real) if real else None, "per_kept_opportunity": round(tot / kept) if kept else None}
out = {"summary": summary, "calls": rows}
Path(f"data/experiments/pilot/BATCH{b}_REPORT.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print(json.dumps(summary, ensure_ascii=False, indent=1))
