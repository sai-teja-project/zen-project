"""correctness-1 FINAL plan selection (seed 2901; pre-registered registries/evaluation/correctness_1_final.yaml). Deterministic and reproducible; no model call.
1. candidates = v2_run --mock --seed 2901 --calls 40 (20 hi + 20 ta, all with plants);
2. naturalistic = the planner's 3-in-10 rule (indices 1, 4, 7 of each 10): conditions stripped, planned_conditions kept (as in the seed-2801 set);
3. every candidate is assembled in a FRESH one-plan process under profile zen-v3-gold-c1 (screen_preflight.assemble_fresh) and rejected if it has no feasible situation, fails the prompt-reading
   gates, fails caller-view sync, or carries an infeasible stt_confusion plant (plant-feasibility/1);
4. the first 15 clean hi and the first 15 clean ta candidates, in candidate order, are the 30 plans; arms: c1 on all 30, c1-control on the first 5 hi + first 5 ta.
Usage: final_plan_select.py --candidates <plans.json> --out <dir>"""
import argparse, hashlib, json, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src")); sys.path.insert(0, str(REPO / "scripts"))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--candidates", required=True); ap.add_argument("--out", required=True); a = ap.parse_args()
    import screen_preflight as SP
    cand = json.loads(Path(a.candidates).read_text()); out = Path(a.out).expanduser(); out.mkdir(parents=True, exist_ok=True)
    for k, p in enumerate(cand):
        p["seed"] = 2901
        if k % 10 in (1, 4, 7) and p.get("conditions"):
            p["planned_conditions"] = p["conditions"]; p["conditions"] = []; p["mode"] = "naturalistic"; p["naturalistic_by"] = "correctness-1 final plan set (planner's 3-in-10 rule: indices 1,4,7 of each 10)"
    try: sync = {c.get("plan_id"): c for c in SP.caller_sync_preflight([dict(p) for p in cand])}
    except Exception as e: sync = {}; print("caller sync failed", e)
    rows = []
    for p in cand:
        job = {"id": f"c1__{p['plan_id']}", "setting": "c1", "profile": "zen-v3-gold-c1", "plan": p}
        r = SP.assemble_fresh(job); why = []
        if r.get("error"): why.append("assembly: " + str(r["error"])[:80])
        else:
            why += [f"spec-rule: {x}"[:80] for x in (r.get("prompt_rule_issues") or [])]; why += [f"plant: {x}"[:100] for x in (r.get("plant_infeasible") or [])]
        sc = sync.get(p["plan_id"]) or {}
        if sc.get("mismatches") or sc.get("error"): why.append("caller-view sync")
        rows.append({"plan_id": p["plan_id"], "language": p["language"], "mode": p["mode"], "archetype": p["archetype"], "clean": not why, "why": why})
    chosen = []; cnt = {"hi-IN": 0, "ta-IN": 0}
    for p, r in zip(cand, rows):
        if r["clean"] and cnt[p["language"]] < 15: cnt[p["language"]] += 1; chosen.append(p)
    for lang in cnt: pass
    seen = {"hi-IN": 0, "ta-IN": 0}
    for p in chosen:
        seen[p["language"]] += 1; p["arms"] = ["c1", "c1-control"] if seen[p["language"]] <= 5 else ["c1"]
    (out / "plans.json").write_text(json.dumps(chosen, ensure_ascii=False, indent=1))
    sel = {"candidates": len(cand), "clean": sum(r["clean"] for r in rows), "chosen": [p["plan_id"] for p in chosen], "by_language": cnt, "naturalistic": sum(1 for p in chosen if p["mode"] == "naturalistic"),
           "control_plans": [p["plan_id"] for p in chosen if "c1-control" in p["arms"]], "rejected": [r for r in rows if not r["clean"]], "plans_sha256": hashlib.sha256((out / "plans.json").read_bytes()).hexdigest()}
    (out / "PLAN_SELECTION.json").write_text(json.dumps(sel, indent=1, ensure_ascii=False)); print(json.dumps({k: v for k, v in sel.items() if k not in ("chosen", "control_plans")}, ensure_ascii=False)[:1500])


main()
