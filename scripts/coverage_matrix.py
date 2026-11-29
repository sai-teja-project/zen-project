"""Axis/sub-axis coverage matrix for the POC (no model calls). Columns:
applicability (contract status) | prospective (situation archetype opportunity hints + contract levers sampled) |
realized (discovery proposals that passed deterministic verification) | qualified (passed the mutation gate) |
independent trace families with a qualified item | unsupported capability | gap. Never counts keywords, voice
phenomena or planned scenarios as coverage. Also writes an adaptive-planning dry run from QUALIFIED deficits.
Usage: python scripts/coverage_matrix.py <downstream_dir> <out_dir> [target_per_sub_axis=2]"""
import collections, json, sys
from pathlib import Path

from zen.evaluation.contracts import contracts
from zen.registries.domain import load_scenarios
from zen.registries.taxonomy import load_taxonomy
from zen.simulation.situation import load, situations_dir
from zen.simulation.synthesis import plan_synthesis

ds, out = Path(sys.argv[1]), Path(sys.argv[2]); tgt = int(sys.argv[3]) if len(sys.argv) > 3 else 2
out.mkdir(parents=True, exist_ok=True)
import yaml
from zen.paths import PROMPTS
RUB = set((yaml.safe_load((PROMPTS.parent / "registries/evaluation/subaxis_rubrics/active_draft.yaml").read_text()) or {}).get("rubrics", {}) or {})
tax = load_taxonomy(); C = contracts(); scs = load_scenarios("automotive")
arch = {s: load(situations_dir() / f"{s}.yaml").archetype for s in ("SIT-SALES-01", "SIT-ESTIMATE-01", "SIT-COMPLAINT-01")}
prosp = collections.Counter()
for s, a in arch.items():
    for h in {".".join(h.split(".")[:2]) for h in scs[a].opportunity_hints}:
        prosp[h] += 1
realized, qualified, fams, applic_seen = collections.Counter(), collections.Counter(), collections.defaultdict(set), collections.Counter()
Q = set(json.loads((ds / "QUARANTINE.json").read_text())["traces"]) if (ds / "QUARANTINE.json").exists() else set()
quarantined_items = collections.Counter()
cand = {}
for cf in sorted(ds.parent.glob("candidate-eval-poc/CANDIDATE_EVAL_MERGED.json")):
    for m, v in json.loads(cf.read_text())["candidates"].items():
        for sa, vv in v["by_sub_axis"].items():
            cand.setdefault(sa, {})[m] = vv
for f in sorted(ds.glob("*__downstream.json")):
    d = json.loads(f.read_text()); fam = f.name.split("__")[1]
    key = f.name.split("__")[0] + "/" + "__".join(f.name.split("__")[1:4])
    if key in Q:
        for p in d["hardened"].get("verified", []):
            quarantined_items[p["sub_axis_id"]] += 1
        continue
    for a in d["discovery"].get("assessments", []):
        if a.get("applicable"):
            applic_seen[a["sub_axis_id"]] += 1
    for p in d["discovery"].get("verified", []):
        realized[p["sub_axis_id"]] += 1
    for p in d["hardened"].get("verified", []):
        qualified[p["sub_axis_id"]] += 1; fams[p["sub_axis_id"]].add(fam)
rows = []
for ax in tax.axes:
    for sa in ax.sub_axes:
        c = C.get(sa.id) or {}
        st = c.get("status") or ("rubric_only_no_contract" if sa.id in RUB else "no_contract")
        sup = st.startswith("supported") or st == "rubric_only_no_contract"
        q = qualified[sa.id]
        gap = ("unsupported: " + st) if not sup else ("met" if len(fams[sa.id]) >= tgt else f"needs {tgt - len(fams[sa.id])} more independent families")
        rows.append({"axis": ax.id, "axis_name": ax.name, "sub_axis": sa.id, "name": sa.name, "contract_status": st,
                     "prospective_situations": prosp[sa.id], "levers": c.get("levers") or [], "judged_applicable_boundaries": applic_seen[sa.id],
                     "realized_verified": realized[sa.id], "qualified": q, "qualified_families": len(fams[sa.id]), "quarantined_items": quarantined_items[sa.id],
                     "candidate_results": cand.get(sa.id, {}), "gap": gap})
(out / "COVERAGE_MATRIX.json").write_text(json.dumps(rows, indent=1))
qd = {(r["sub_axis"], "hi-IN"): r["qualified_families"] for r in rows}
targets = {r["sub_axis"]: tgt for r in rows if r["contract_status"].startswith("supported") or r["contract_status"] == "rubric_only_no_contract"}
plan = plan_synthesis(qd, targets, "hi-IN", max_situations=8, seed=11)
(out / "ADAPTIVE_PLAN_DRYRUN.json").write_text(json.dumps({"target_families_per_sub_axis": tgt, "basis": "qualified families only",
                                                            "deficits": {k: v for k, v in targets.items() if qd.get((k, 'hi-IN'), 0) < v},
                                                            "plan": plan}, indent=1))
for r in rows:
    print(f"{r['sub_axis']:8} {r['contract_status'][:23]:23} pro={r['prospective_situations']} app={r['judged_applicable_boundaries']:2} real={r['realized_verified']:2} qual={r['qualified']:2} fam={r['qualified_families']} quar={r['quarantined_items']} {r['gap']}")
print(json.dumps(plan, indent=1)[:2500])
