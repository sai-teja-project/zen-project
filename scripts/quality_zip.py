"""Complete downloadable review ZIP for an engine run + consolidated comparison against previous-generation baselines.
Contains every attempt (accepted and rejected), readable projections, deployer prompts/tool schemas/business states/
receipts (via review_bundle.py), sampled configs, semantic review, discovery (pre- and post-mutation), checkpoints,
mutation logs, adaptive allocation history (plans per round + run log), model usage, realisation measurement.
Usage: python scripts/quality_zip.py <run> <baseline_run> [<baseline_realisation.json>]
Development/calibration artifacts only: nothing here is a benchmark item."""
import json, subprocess, sys, zipfile
from collections import Counter
from pathlib import Path

from zen.evaluation.realization import measure_datasets

name, base = sys.argv[1], sys.argv[2]
base_real = Path(sys.argv[3]) if len(sys.argv) > 3 else Path("data/experiments/realization-v1/BASELINE.json")
R = Path("data/runs") / name
py = sys.executable
for s in ("scripts/review_bundle.py", "scripts/review_page.py"):
    subprocess.run([py, s, name], check=False)


def metrics(run: str) -> dict:
    Rr = Path("data/runs") / run
    led = json.load(open(Rr / "ledger.json")); acc = led["accepted"]
    cost = json.load(open(Rr / "export" / "cost.json"))
    mut = [m for f in Rr.glob("discovery_r*.json") if not f.name.endswith(".pre_mutation.json")
           for x in json.load(open(f)) for m in x.get("mutation_log", [])]
    st = Counter(m["status"] for m in mut)
    verified = sum(len(a.get("verified_sub_axes", [])) for a in acc)
    pre = sum(len(a.get("verified_sub_axes_pre_mutation", a.get("verified_sub_axes", []))) for a in acc)
    n = len(acc) or 1
    return {"run": run, "attempts": len(led["attempts"]), "accepted": len(acc),
            "acceptance_rate": round(len(acc) / max(1, len(led["attempts"])), 2),
            "rounds": len(led.get("rounds", [])),
            "languages": dict(Counter(a["language"] for a in acc)), "scenarios": dict(Counter(a["scenario"] for a in acc)),
            "modes": dict(Counter(a["mode"] for a in acc)),
            "business_outcomes": dict(Counter(f'{a["scenario"]}:{a.get("outcome")}' for a in acc)),
            "distinct_tool_paths": len({json.dumps(a.get("tool_path")) for a in acc}),
            "phenomena_per_call": round(sum(len(a.get("phenomena") or []) for a in acc) / n, 2),
            "sub_axis_opportunities_pre_mutation": pre, "qualified_after_mutation": verified,
            "qualified_per_call": round(verified / n, 2),
            "distinct_qualified_sub_axes": sorted({s for a in acc for s in a.get("verified_sub_axes", [])}),
            "mutation_status": dict(st), "remaining_deficits": led.get("remaining_deficits"),
            "cost_usd": round(cost["total"]["cost_usd"], 2), "usd_per_accepted": round(cost["total"]["cost_usd"] / n, 2)}


new_real = measure_datasets([name])
cmp = {"note": "Development/calibration comparison. Small n; differences are indicative, not significant. "
               "Baselines were generated with prompt v5/v6 and sampling profile v1.",
       "this_run": metrics(name), "baseline_run": metrics(base),
       "realisation": {"this_run": new_real, "baseline": json.load(open(base_real))}}
(R / "export" / "COMPARISON.json").write_text(json.dumps(cmp, indent=1, ensure_ascii=False, default=str))

zp = R / "export" / f"{name}_FULL_REVIEW.zip"
roots = [(R, "run"), (Path("data/datasets") / name, "dataset_all_attempts"), (Path("data/sandbox_sessions") / name, "sandbox_receipts"),
         (Path("specs") / f"{name.replace('-', '_')}.yaml", "spec"), (Path("prompts/trace_generation/v7"), "prompts_v7"),
         (Path("registries/evaluation/opportunity_contracts.yaml"), "registries"), (Path("registries/knowledge"), "registries/knowledge"),
         (Path("registries/domains/automotive"), "registries/domains_automotive"), (Path("configs/sampling/automotive_all.yaml"), "registries")]
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    for src, dst in roots:
        if not src.exists():
            continue
        files = [src] if src.is_file() else [p for p in src.rglob("*") if p.is_file()]
        for p in files:
            if p.suffix == ".zip":
                continue
            rel = p.name if src.is_file() else p.relative_to(src)
            z.write(p, f"{name}/{dst}/{rel}")
print(zp, zp.stat().st_size)
