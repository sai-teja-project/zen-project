"""Historical audit for the 2026-11-19 measurement-integrity defects. Read-only on original artifacts; writes ONLY
data/MEASUREMENT_INTEGRITY_AUDIT.json and a MEASUREMENT_VALIDITY.json marker next to each affected run/release.
 D1 wrong-boundary qualification: the gate tested the first applicable checkpoint of a single-opportunity extraction
    (legacy extract without opportunity_only); affected when that checkpoint's boundary != the opportunity's boundary
 D2 unqualified export: exported checkpoints at boundaries/sub-axes with no gate-verified opportunity (runtime-derived)
 D3 no qualification record (pre-identity gate): cannot be tied to an exact item + scoring version
Frozen releases (data/benchmark_versions/*) are checked for checkpoints without a qualification record."""
import json, sys
from pathlib import Path

from zen.checkpoints.extract import extract
from zen.evaluation.discovery import to_opportunity
from zen.generation.world import build_world
from zen.schemas.config import ScenarioConfig
from zen.schemas.trace import Trace
from zen.storage.store import Dataset, read_jsonl

D = Path("data"); report = {"audit": "measurement-integrity 2026-11-19", "runs": {}, "releases": {}}


def legacy_first_cp(t, w, p):
    t2 = t.model_copy(update={"opportunities": [to_opportunity(p, 1)]})
    cps, _ = extract(t2, w, make_twins=False)
    cps = [c for c in cps if c.hidden.applicable_sub_axis_ids]
    return cps[0].boundary_event_id if cps else None


for R in sorted((D / "runs").iterdir()):
    disc_files = [f for f in R.glob("discovery_r*.json") if not f.name.endswith(".pre_mutation.json")]
    exp = R / "export" / "checkpoints_hidden.jsonl"
    if not disc_files or "PARTIAL-superseded" in R.name:
        continue
    disc = {x["trace_id"]: x for f in disc_files for x in json.load(open(f))}
    gated = any(x.get("harden_version") for x in disc.values())
    rec = {"gated": gated, "harden_versions": sorted({x.get("harden_version") for x in disc.values() if x.get("harden_version")}),
           "D1_wrong_boundary_tests": 0, "D1_wrong_boundary_qualified": 0, "gate_tests": 0, "D2_unqualified_exported": 0,
           "exported": 0, "D3_items_without_qualification_record": 0}
    try:
        ds = Dataset(R.name); cfgs = {c.config_id: c for c in read_jsonl(ds.configs, ScenarioConfig)}
        traces = {t.trace_id: t for t in read_jsonl(ds.raw, Trace)}
    except Exception as e:  # noqa: BLE001
        rec["error"] = f"dataset unavailable: {e}"[:200]; report["runs"][R.name] = rec; continue
    if gated:
        for tid, x in disc.items():
            t = traces.get(tid)
            if t is None or t.provenance.config_id not in cfgs:
                continue
            w = build_world(cfgs[t.provenance.config_id])
            qual = {(v["boundary_event_id"], v["sub_axis_id"]) for v in x.get("verified", [])}
            for p in x.get("verified_before_mutation", []):
                rec["gate_tests"] += 1
                b = legacy_first_cp(t, w, p)
                if b and b != p["boundary_event_id"]:
                    rec["D1_wrong_boundary_tests"] += 1
                    rec["D1_wrong_boundary_qualified"] += (p["boundary_event_id"], p["sub_axis_id"]) in qual
            rec["D3_items_without_qualification_record"] += sum(not v.get("qualification") for v in x.get("verified", []))
    if exp.exists():
        allowed = {(tid, v["boundary_event_id"], s) for tid, x in disc.items() for v in x.get("verified", []) for s in [v["sub_axis_id"]]}
        for l in open(exp):
            if not l.strip():
                continue
            c = json.loads(l); h = c["hidden"]; rec["exported"] += 1
            ok = any((c["parent_trace"], ev, s) in allowed for s in h["applicable_sub_axis_ids"] for ev in h.get("evidence_event_ids", []))
            rec["D2_unqualified_exported"] += not ok
    affected = rec["D1_wrong_boundary_tests"] or rec["D2_unqualified_exported"] or (gated and rec["D3_items_without_qualification_record"])
    rec["valid_for_measurement"] = False if (affected or not gated) else True
    rec["status"] = ("INVALID for measurement until revalidated with the identity-bound gate" if affected else
                     "never gated: not valid for measurement" if not gated else "no defect found")
    report["runs"][R.name] = rec
    (R / "MEASUREMENT_VALIDITY.json").write_text(json.dumps({**rec, "audit": report["audit"], "originals_preserved": True}, indent=1))

for V in sorted((D / "benchmark_versions").glob("*")) if (D / "benchmark_versions").exists() else []:
    f = V / "checkpoints_full.jsonl"
    if not f.exists():
        continue
    n = unq = 0
    for l in open(f):
        if l.strip():
            n += 1; unq += not ((json.loads(l).get("hidden") or {}).get("qualification") or {}).get("item_key")
    rec = {"checkpoints": n, "without_qualification_record": unq, "valid_for_measurement": unq == 0,
           "status": "INVALID for measurement (no qualification records; frozen before the measurement gate existed)" if unq else "ok"}
    report["releases"][V.name] = rec
    (V / "MEASUREMENT_VALIDITY.json").write_text(json.dumps({**rec, "audit": report["audit"], "originals_preserved": True}, indent=1))

(D / "MEASUREMENT_INTEGRITY_AUDIT.json").write_text(json.dumps(report, indent=1))
for k, v in report["runs"].items():
    print(f"{k:38s} gated={v.get('gated')} tests={v.get('gate_tests')} D1={v.get('D1_wrong_boundary_tests')} (qualified {v.get('D1_wrong_boundary_qualified')}) "
          f"exported={v.get('exported')} D2={v.get('D2_unqualified_exported')} D3={v.get('D3_items_without_qualification_record')} -> {v.get('status', v.get('error'))}")
for k, v in report["releases"].items():
    print("RELEASE", k, v)
