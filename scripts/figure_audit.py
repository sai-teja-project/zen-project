"""Audit (₹0, no model call): figure-check/1 over every stored caller view and over the planned situations. Counts and patterns only; no conversation text.
Usage: figure_audit.py [--out docs/experiments/figure_check/AUDIT.json]"""
import argparse, collections, glob, json, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src")); sys.path.insert(0, str(REPO / "scripts"))
EXP = Path.home() / "zen_experiments"
PLAN_FILES = [REPO / "docs/experiments/equiv_b2/plans.json", REPO / "docs/experiments/equiv_b2/plans_original_40.json", EXP / "gold-t4/plans.json", EXP / "gold-t5/plans.json", EXP / "gold-t3/plans.json"]


def summarise(rows):
    rec = [v for r in rows for v in r["v"] if v["role"] == "record"]; other = [v for r in rows for v in r["v"] if v["role"] != "record"]
    return {"views": len(rows), "views_with_record_violation": sum(1 for r in rows if any(v["role"] == "record" for v in r["v"])), "record_violations": len(rec),
            "views_with_unverifiable_only": sum(1 for r in rows if r["v"] and not any(v["role"] == "record" for v in r["v"])), "unverifiable_figures": len(other),
            "by_section": dict(collections.Counter(v["section"] for v in rec)), "by_kind": dict(collections.Counter(v["kind"] for v in rec)),
            "top_figures": collections.Counter(v["figure"] for v in rec).most_common(8)}


def main():
    from zen.engine import figure_check as FC
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default=str(REPO / "docs/experiments/figure_check/AUDIT.json")); a = ap.parse_args()
    stored, seen = [], set()
    for f in sorted(glob.glob(str(EXP / "**/calls/P2*.json"), recursive=True)):
        d = json.loads(Path(f).read_text()); cv = (d.get("side") or {}).get("caller_view"); st = d["trace"].get("initial_state")
        if not cv or not st: continue
        key = (d["plan"]["plan_id"], json.dumps(cv, sort_keys=True)[:300])
        if key in seen: continue
        seen.add(key); stored.append({"id": d["plan"]["plan_id"], "src": Path(f).parts[-4] if "calls" in Path(f).parts else "?", "v": FC.violations(cv, st), "situation": d["plan"].get("situation_id")})
    planned, errs = [], 0
    from zen.engine import caller_sync as CS, v3 as V3
    import v2_run as R
    ids = set()
    for pf in PLAN_FILES:
        if not pf.exists(): continue
        plans = json.loads(pf.read_text()); plans = plans if isinstance(plans, list) else plans.get("plans", [])
        for p in plans:
            if p["plan_id"] in ids: continue
            ids.add(p["plan_id"])
            try:
                sit = R.feasible_situation(p)
                if sit is None: errs += 1; continue
                world, vmap = V3.prepare_world(p, sit); cview = CS.synced_view(sit, world, vmap)
                planned.append({"id": p["plan_id"], "v": FC.violations(cview, world.initial_state, sit), "situation": getattr(sit, "id", None)})
            except Exception: errs += 1
    out = {"check": FC.VERSION, "stored": summarise(stored), "planned": {**summarise(planned), "plans_skipped_or_error": errs},
           "stored_violation_ids": [r["id"] for r in stored if any(v["role"] == "record" for v in r["v"])],
           "planned_violation_ids": [r["id"] for r in planned if any(v["role"] == "record" for v in r["v"])],
           "situations_with_record_violation": sorted({r["situation"] for r in stored + planned if r["situation"] and any(v["role"] == "record" for v in r["v"])})}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True); Path(a.out).write_text(json.dumps(out, indent=1, default=str)); print(json.dumps({k: v for k, v in out.items() if "ids" not in k}, indent=1, default=str)[:3000])


if __name__ == "__main__":
    main()
