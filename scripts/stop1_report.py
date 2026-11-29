"""STOP 1 report (owner spec): acceptance rate and INR per ACCEPTED call by stage, rejections by gate, realisation per sub-axis,
realism rejection rate, projection to target, coverage statement; writes STOP1_REPORT.json. Usage: stop1_report.py <batch_dir> [prior_ledger ...]"""
import collections, json, math, os, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
os.environ.setdefault("ZEN_PROFILE", "zen-v2")
from zen.engine.coverage_control import control
from zen.engine.v2_freeze import cost_report, coverage_statement

out = Path(sys.argv[1]); led = json.loads((out / "ledger.json").read_text()); plans = json.loads((out / "plans.json").read_text())
acc = len(led["calls"]); att = acc + len(led["rejected"]); rej = collections.Counter(); gate_any = collections.Counter()   # calls actually run
for r in led["rejected"]:
    rej[r["gate"]] += 1
    gs = {r["gate"]} if r["gate"] in ("spec_rule_mismatch", "no_situation", "realisation", "runner_error") else {x.split(":")[0] for x in r["reasons"]}
    for g in gs: gate_any[g] += 1
cost = cost_report([out / "api_ledger.jsonl"], acc, att)
cc = control(out)
proj = {}
for s, r in cc["rows"].items():
    per_call = r["counted"] / att if att else 0
    proj[s] = math.ceil((r["target"] - r["counted"]) / per_call) if per_call else None
need = [v for v in proj.values() if v is not None]
calls_needed = max(need) if need else None
inr_per_attempt = cost["per_attempted_inr"]
rep = {"coverage_statement": coverage_statement(), "attempted": att, "accepted": acc, "acceptance_rate": round(acc / att, 3) if att else None,
       "rejections_primary_gate": dict(rej), "rejections_any_gate": dict(gate_any),
       "realism_rejection_rate": round(gate_any.get("realism", 0) / att, 3) if att else None,
       "cost": cost, "inr_per_accepted_call": cost["per_accepted_inr"],
       "realisation_per_sub_axis": {s: {"aimed": r["aimed"], "realised": r["realised"], "rate": round(r["realised"] / r["aimed"], 3) if r["aimed"] else None,
                                       "counted": r["counted"], "target": r["target"], "route": r["route"]} for s, r in cc["rows"].items()},
       "projection": {"calls_needed_per_sub_axis": proj, "calls_needed": calls_needed,
                      "projected_total_inr": round(calls_needed * inr_per_attempt, 0) if calls_needed and inr_per_attempt else None,
                      "unprojectable": sorted(s for s, v in proj.items() if v is None),
                      "method": "per sub-axis: (target - counted) / (counted per attempted call); calls needed = the max; INR = calls x measured INR per attempted call"}}
prior = [Path(p) for p in sys.argv[2:]]
if prior:
    from zen.providers.costs import rows
    rep["prior_attempt_spend_usd"] = round(sum(r.get("cost_usd") or 0 for r in rows(*prior)), 4)
(out / "STOP1_REPORT.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False)); print(json.dumps(rep, indent=1, ensure_ascii=False))
