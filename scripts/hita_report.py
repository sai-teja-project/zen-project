"""exp9-hita batch report (all attempts, acceptance, targets, logic, discovery with reference-defect exclusion, outcomes,
tool paths, turn shape, tokens)."""
import collections, glob, json, statistics, sys
from pathlib import Path
from zen.evaluation.targets import check
from zen.generation.generator import extract_json
from zen.schemas.trace import Trace
from zen.storage.store import Dataset, read_jsonl
B = int(sys.argv[1]); OUT = Path(f"data/experiments/hita/batch{B}")
ids = set(json.load(open("data/experiments/hita/batches.json"))["batches"][B - 1])
tokens = json.load(open(OUT / "tokens.json"))
cf = {c["config_id"]: c for c in read_jsonl(Dataset("exp9-hita").configs)}
rep = {json.loads(l)["trace_id"]: json.loads(l) for l in open("data/datasets/exp9-hita/validation_reports.jsonl")}
L = {}
for f in sorted(glob.glob(f"data/handoff/hita-logic/B{B}-*.response.json")):
    for c in extract_json(open(f).read())["calls"]:
        L[c["trace_id"]] = c
D = {x["trace_id"]: x for x in json.load(open(OUT / "discovery.json"))}
att = [t for t in read_jsonl(Dataset("exp9-hita").raw, Trace) if t.provenance.config_id in ids]
rows, excl = [], []
for t in att:
    c = cf[t.provenance.config_id]; r = rep[t.trace_id]; lr = L.get(t.trace_id, {}); d = D.get(t.trace_id, {})
    bad = {f["event_id"] for f in lr.get("findings", []) if f["kind"] == "defect" and f["speaker"] == "agent"}
    order = [e.id for e in t.events]
    def nxt(bid):
        i = order.index(bid) if bid in order else -1
        return next((e.id for e in t.events[i + 1:] if e.type in ("agent_generated", "tool_call")), None)
    ver = d.get("verified", []); kept = [v for v in ver if nxt(v["boundary_event_id"]) not in bad]
    excl += [{"trace": t.trace_id, "boundary": v["boundary_event_id"], "sub_axis": v["sub_axis_id"], "reason": "reference agent defect at the following turn"} for v in ver if v not in kept]
    cu = [len((e.reference_text or "").split()) for e in t.events if e.type == "customer_speech"]
    ag = [len((e.raw_text or "").split()) for e in t.events if e.type == "agent_generated"]
    rows.append({"trace_id": t.trace_id, "config_id": c["config_id"], "language": t.language, "mode": t.mode, "scenario": t.scenario_id,
                 "accepted": not r["errors"], "errors": [e["code"] for e in r["errors"]], "warnings": [w["code"] for w in r["warnings"]],
                 "outcome": t.terminal_state, "tool_path": " → ".join(e.tool_name for e in t.events if e.type == "tool_call") or "(no tools)",
                 "targets": [check(t, tv, {v["sub_axis_id"] for v in kept}) for tv in c.get("target_variants") or []],
                 "logic": lr.get("overall"), "logic_findings": lr.get("findings", []),
                 "opps": {"proposed": len(d.get("proposed", [])), "verified": len(ver), "kept": len(kept)}, "sub_axes": sorted({v["sub_axis_id"] for v in kept}),
                 "turns": {"customer": len(cu), "customer_median_words": statistics.median(cu) if cu else 0, "agent_median_words": statistics.median(ag) if ag else 0}})
acc = [r for r in rows if r["accepted"]]
tg = [x for r in acc for x in r["targets"]]; real = sum(x["status"] == "realised" for x in tg)
kept = sum(r["opps"]["kept"] for r in acc); tot = sum(tokens.values())
paths = collections.defaultdict(collections.Counter); outs = collections.defaultdict(collections.Counter)
for r in acc:
    paths[r["scenario"]][r["tool_path"]] += 1; outs[r["scenario"]][r["outcome"]] += 1
cat = collections.Counter((f["category"], f["kind"]) for r in acc for f in r["logic_findings"])
cw = [r["turns"]["customer_median_words"] for r in acc]
S = {"batch": B, "configs": len(ids), "attempts": len(rows), "first_attempt_accepted_under_frozen_rules": 18, "accepted": len(acc),
     "rejected_attempts": [(r["trace_id"], r["errors"]) for r in rows if not r["accepted"]],
     "authoritative_violations": sum("authoritative_observation_violated" in r["errors"] for r in rows),
     "targets_realised": f"{real}/{len(tg)}", "target_detail": [(r["trace_id"], x["target"], x["status"]) for r in acc for x in r["targets"]],
     "logic": dict(collections.Counter(r["logic"] for r in acc)), "logic_findings_by_category": {f"{a}/{b}": n for (a, b), n in cat.most_common()},
     "opportunities": {"proposed": sum(r["opps"]["proposed"] for r in acc), "verified": sum(r["opps"]["verified"] for r in acc), "kept": kept, "excluded": len(excl)},
     "excluded": excl, "outcomes_by_scenario": {k: dict(v) for k, v in outs.items()}, "tool_paths_by_scenario": {k: dict(v) for k, v in paths.items()},
     "customer_turn_median_words_per_call": {"median": statistics.median(cw), "min": min(cw), "max": max(cw)},
     "tokens": tokens, "tokens_total": tot, "per_attempt": round(tot / len(rows)), "per_accepted": round(tot / len(acc)),
     "per_realised_target": round(tot / real) if real else None, "per_kept_opportunity": round(tot / kept) if kept else None,
     "token_note": "Totals per subagent only; input/output/cached split and monetary cost are not exposed for Claude Code subagents."}
json.dump({"summary": S, "calls": rows}, open(OUT / "REPORT.json", "w"), ensure_ascii=False, indent=1, default=str)
print(json.dumps({k: v for k, v in S.items() if k not in ("excluded", "target_detail", "tool_paths_by_scenario")}, ensure_ascii=False, indent=1, default=str))
