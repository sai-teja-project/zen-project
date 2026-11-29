"""Coverage for every axis / sub-axis / variant -> data/experiments/discovery/VARIANT_COVERAGE.{md,csv}.

Sub-axis level: verified discovery opportunities (independent families counted, not checkpoints).
Variant level: only diagnostic targets whose realisation was CHECKED (targets.py) count; discovery does not label
variants, so naturalistic variant attribution is reported as 'not attributed' rather than guessed.
"""
import collections, csv, json, glob
from pathlib import Path
import yaml
from zen.registries.taxonomy import load_taxonomy
D = Path("data/experiments/discovery")
sub = {r["sub_axis"]: r for r in csv.DictReader(open(D / "subaxis_coverage.csv"))}
tr = json.load(open("data/experiments/targets/target_realisation.json"))
real = collections.defaultdict(set); planned = collections.Counter(); failed = collections.Counter()
for r in tr:
    (real[r["target"]].add(r["trace_id"]) if r["status"] == "realised" else failed.update([r["target"]]))
for f in glob.glob("data/datasets/*/configs.jsonl"):
    for l in open(f):
        planned.update(json.loads(l).get("target_variants") or [])
hints = collections.Counter()
for f in glob.glob("registries/domains/automotive/scenarios/*.yaml"):
    hints.update(yaml.safe_load(open(f)).get("opportunity_hints") or [])
rows = []
for a in load_taxonomy().axes:
    for s in a.sub_axes:
        r = sub.get(s.id, {})
        for v in s.variants:
            rows.append({"axis": f"{a.id} {a.name}", "sub_axis": s.id, "sub_axis_name": s.name, "sub_axis_status": r.get("status", "?"),
                         "sub_axis_verified_instances": r.get("realized_instances", "0"), "sub_axis_families": r.get("families", "0"),
                         "variant": v.id, "variant_name": v.name, "scenario_hints": hints[v.id], "planned_in_configs": planned[v.id],
                         "diagnostic_realised_traces": len(real[v.id]), "diagnostic_not_realised": failed[v.id],
                         "variant_status": ("unsupported" if r.get("status") == "unsupported" else "no rubric" if r.get("status") == "no rubric"
                                            else "realised (diagnostic, checked)" if real[v.id] else "planned, never realised" if planned[v.id]
                                            else "possible (scenario hint)" if hints[v.id] else "not attributed / not planned")})
with open(D / "VARIANT_COVERAGE.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
st = collections.Counter(r["variant_status"] for r in rows)
L = ["# Coverage of every axis, sub-axis and variant\n", f"{len(rows)} variants across {len({r['sub_axis'] for r in rows})} sub-axes. Variant status: {dict(st)}.",
     "Sub-axis columns come from verified discovery (independent families, not checkpoints). Variant columns count only",
     "diagnostic targets whose realisation was checked; discovery does not attribute variants, so naturalistic evidence",
     "is reported at sub-axis level only. Native validation: none.\n",
     "| sub-axis | status | verified (families) | variants realised / planned-never-realised / total |", "|---|---|---|---|"]
for sid in sorted({r["sub_axis"] for r in rows}):
    rr = [r for r in rows if r["sub_axis"] == sid]
    L.append(f"| {sid} {rr[0]['sub_axis_name']} | {rr[0]['sub_axis_status']} | {rr[0]['sub_axis_verified_instances']} ({rr[0]['sub_axis_families']}) | "
             f"{sum(r['variant_status'].startswith('realised') for r in rr)} / {sum(r['variant_status'].startswith('planned') for r in rr)} / {len(rr)} |")
(D / "VARIANT_COVERAGE.md").write_text("\n".join(L) + "\n")
print(len(rows), dict(st))
