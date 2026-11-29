"""POC economics: measured unit costs (screening ledgers, downstream ledger, candidate-eval ledger) x editable
assumptions (experiments/economics/assumptions.yaml) -> per-unit costs, method comparison, projections at
1K/10K/50K/100K accepted traces (low/base/high, USD+INR), construction vs per-candidate evaluation.
All API figures are ESTIMATES (Sonnet list price; Gemini/DeepSeek proxy-reported); no provider invoice was available.
Usage: python scripts/project_budget.py <screening_v2_dir> <downstream_dir> <candidate_eval_dir> <out.json>"""
import collections, json, sys
from pathlib import Path
import yaml

v2, ds, ce, outp = map(Path, sys.argv[1:5])
A = yaml.safe_load((Path(__file__).parents[1] / "experiments/economics/assumptions.yaml").read_text())
fx = A["fx"]["usd_inr"]


def ledger(p):
    rows = [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []
    return rows, sum(r.get("cost_usd") or 0 for r in rows)


cb = json.loads((v2 / "COST_BREAKDOWN.json").read_text())["breakdown"]
man = json.loads((v2 / "MANIFEST.json").read_text())["calls"]
methods = {}
for m in "ABC":
    calls = [c for c in man if c["method"] == m]
    realised = [c for c in calls if c["status"] == "realised"]
    acc = [c for c in calls if (c.get("automated_acceptance") or {}).get("accepted")]
    cost = cb[f"method:{m}"]["cost_usd"]
    methods[m] = {"attempted": len(calls), "completed": len(realised), "automated_accepted": len(acc), "cost_usd": round(cost, 4),
                  "per_attempted": round(cost / len(calls), 4), "per_completed": round(cost / max(1, len(realised)), 4),
                  "per_accepted": round(cost / len(acc), 4) if acc else None, "requests": cb[f"method:{m}"]["requests"]}

summ = json.loads((ds / "DOWNSTREAM_SUMMARY.json").read_text())
done = [s for s in summ if "skipped" not in s]
_, ds_cost = ledger(ds / "api_ledger.jsonl")
q_items = sum(s["qualified"] for s in done)
down = {"traces_processed": len(done), "cost_usd": round(ds_cost, 4), "per_trace": round(ds_cost / max(1, len(done)), 4),
        "proposed": sum(s["proposed"] for s in done), "verified_deterministic": sum(s["verified_deterministic"] for s in done),
        "qualified": q_items, "qualified_per_trace": round(q_items / max(1, len(done)), 3),
        "traces_with_any_qualified": sum(1 for s in done if s["qualified"])}

rep = json.loads((ce / "CANDIDATE_EVAL_REPORT.json").read_text()) if (ce / "CANDIDATE_EVAL_REPORT.json").exists() else {}
cl, ce_cost = ledger(ce / "api_ledger.jsonl")
by_model = collections.defaultdict(float)
for r in cl:
    by_model[r.get("profile") or r.get("model") or "?"] += r.get("cost_usd") or 0
ncand = max(1, len(rep.get("candidates", {})))
n_items = rep.get("checkpoints", 0)
cand = {"checkpoints": n_items, "candidates": list(rep.get("candidates", {})), "cost_usd": round(ce_cost, 4),
        "cost_by_model": {k: round(v, 4) for k, v in by_model.items()},
        "per_item_per_candidate": round(ce_cost / max(1, n_items * ncand), 5)}

rec = "B"
base_gen_per_acc = methods[rec]["per_accepted"]
acc_rate = methods[rec]["automated_accepted"] / methods[rec]["attempted"]
proj = {}
for sc, k in A["scenarios"].items():
    lang_f = sum(A["language_token_factor"][l] * w for l, w in A["language_mix"].items())
    rate = min(A["acceptance_rate_cap"], acc_rate * k["acceptance_rate_factor"])
    per_att = methods[rec]["per_attempted"] * k["cost_multiplier"] * lang_f * (1 + k["retry_overhead"])
    per_acc_gen = per_att / rate
    per_acc_down = down["per_trace"] * k["cost_multiplier"] * lang_f * A["downstream_share_of_traces"]
    q_per = max(1e-9, down["qualified_per_trace"] / k["cost_multiplier"] if sc == "high" else down["qualified_per_trace"] * (1.0 if sc == "base" else 1.2))
    rows = {}
    for n in A["scales"]:
        gen = per_acc_gen * n; dwn = per_acc_down * n
        infra = A["recurring_non_inference"]["storage_compute_usd_per_1000_traces"] * n / 1000
        h = A["recurring_non_inference"]["human_audit"]
        audit = n * h["sample_rate"] * h["minutes_per_trace"] / 60 * h["usd_per_hour"]
        total = gen + dwn + infra + audit
        items = n * q_per
        rows[n] = {"generation_usd": round(gen), "discovery_qualification_usd": round(dwn), "infra_usd": round(infra), "human_audit_usd": round(audit),
                   "recurring_total_usd": round(total), "recurring_total_inr": round(total * fx), "attempted_traces": round(n / rate),
                   "expected_qualified_items": round(items),
                   "candidate_eval_usd_per_candidate": round(items * cand["per_item_per_candidate"] * k["cost_multiplier"], 2)}
    proj[sc] = {"acceptance_rate": round(rate, 3), "per_attempted_usd": round(per_att, 4), "per_accepted_usd": round(per_acc_gen + per_acc_down, 4),
                "language_token_factor": round(lang_f, 3), "scales": rows}
one = {k: v for k, v in A["one_time"].items() if isinstance(v, dict)}
one_t = {lvl: sum(v[f"usd_{lvl}"] * (A["one_time"]["domains_planned"] if "per_domain" in k else 1) for k, v in one.items()) for lvl in ("low", "base", "high")}
out = {"basis": "ESTIMATED API expenditure (Sonnet list price; Gemini/DeepSeek proxy-reported); NOT provider billing", "fx": A["fx"],
       "methods_v2": methods, "recommended_method": rec, "downstream": down, "candidate_eval": cand,
       "a_vs_recommended": {"per_accepted_A": methods["A"]["per_accepted"], "per_accepted_rec": base_gen_per_acc},
       "projections": proj, "one_time_usd": one_t, "one_time_inr": {k: round(v * fx) for k, v in one_t.items()},
       "assumptions_file": "experiments/economics/assumptions.yaml",
       "caveats": ["n=3 calls per method: acceptance rates are indicative only", "acceptance is AUTOMATED (validator + model review), not human",
                   "language factors are assumptions until measured", "qualified-item yield measured on Hindi screening traces only"]}
outp.write_text(json.dumps(out, indent=1)); print(json.dumps({k: out[k] for k in ("methods_v2", "downstream", "candidate_eval", "one_time_usd")}, indent=1))
for sc, p in proj.items():
    print(sc, p["acceptance_rate"], p["per_accepted_usd"], {n: (r["recurring_total_usd"], r["recurring_total_inr"]) for n, r in p["scales"].items()})
