"""Frozen benchmark-item manifest (manifest/1, 2026-11-23). Stage 5 of the separated pipeline: discovery may be stochastic,
but a PUBLISHED set is frozen here, uniquely identified and independently auditable. Each item records: checkpoint id,
item key, sub-axis, boundary, source trace id and its canonical hash, candidate-input hash, contract (rubric) hash and
version, discovery version and model, enumeration hash, validator code commit and every stage outcome. The manifest id is
the hash of its sorted item records. Re-deriving: re-hash the stored trace and checkpoint and compare.
Usage: freeze_manifest.py <qualified_checkpoints.jsonl> <downstream_dir> <out_manifest.json> <label>"""
import hashlib, json, subprocess, sys
from pathlib import Path

H = lambda o: hashlib.sha256(json.dumps(o, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()
REPO = Path(__file__).resolve().parents[1]

commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, text=True).stdout.strip()
if sys.argv[1] == "--pilot-items":                     # GOLD-T1 adapter: freeze the probe items built from zen-v3 calls (calls/<plan>.json)
    items_f, run, out, label = Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]), sys.argv[5]; items = []
    for l in items_f.read_text().splitlines():
        if not l.strip(): continue
        it = json.loads(l); c = it["checkpoint"]; pid = c["checkpoint_id"].split("-E")[0] if "-E" in c["checkpoint_id"] else c["checkpoint_id"].rsplit("-", 2)[0]
        cf = run / "calls" / f"{pid}.json"; tr = json.loads(cf.read_text())["trace"] if cf.exists() else None
        items.append({"checkpoint_id": c["checkpoint_id"], "sub_axis": it["sub_axis"], "tier": it["tier"], "boundary": c.get("boundary_event_id"),
                      "source_trace_id": (tr or {}).get("trace_id"), "source_trace_sha256": H(tr) if tr else None,
                      "candidate_input_sha256": H(c["candidate_input"]), "generator": ((tr or {}).get("provenance") or {}).get("generator") if tr else None})
    items.sort(key=lambda x: x["checkpoint_id"])
    man = {"version": "manifest/2-pilot", "label": label, "manifest_id": "MAN-" + H(items)[:16], "validator_code_commit": commit, "items": items,
           "n": len(items), "source_export": str(items_f), "source_run": str(run)}
    out.write_text(json.dumps(man, indent=1, ensure_ascii=False)); print(man["manifest_id"], man["n"]); sys.exit(0)
src, ds_dir, out, label = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
ds = {}
for f in ds_dir.glob("*__downstream.json"):
    d = json.loads(f.read_text()); rec = json.loads(Path(d["record"]).read_text())
    models = sorted({json.loads(l).get("model") for l in (ds_dir / "api_ledger.jsonl").read_text().splitlines()
                     if l.strip() and "discovery" in (json.loads(l).get("stage") or "")}) if (ds_dir / "api_ledger.jsonl").exists() else []
    ds[rec["trace"]["trace_id"]] = {"record": d["record"], "trace_sha256": H(rec["trace"]), "discovery": d["discovery"].get("discovery_version"),
                                    "enumeration": (d["discovery"].get("enumeration") or {}).get("sha256"), "discovery_models": models,
                                    "gate": d["source_gate"], "hardened": d["hardened"],
                                    "generator": __import__("zen.simulation.engines", fromlist=["x"]).of_trace(rec["trace"])}
items = []
for l in src.read_text().splitlines():
    if not l.strip():
        continue
    c = json.loads(l); q = c["hidden"]["qualification"]; d = ds.get(c["parent_trace_id"], {})
    mut = next((m for m in (d.get("hardened") or {}).get("mutation_log", []) if (m.get("opportunity") or {}).get("boundary_event_id") == c["boundary_event_id"]), None)
    items.append({"checkpoint_id": c["checkpoint_id"], "item_key": q.get("item_key"), "sub_axis": q.get("sub_axis_id"), "boundary": c["boundary_event_id"],
                  "source_trace_id": c["parent_trace_id"], "source_trace_sha256": d.get("trace_sha256"),
                  "candidate_input_sha256": H(c["candidate_input"]), "contract_sha256": q.get("contract_sha256") or q.get("scoring_version"),
                  "scoring_version": q.get("scoring_version"), "discovery_version": d.get("discovery"), "discovery_models": d.get("discovery_models"),
                  "enumeration_sha256": d.get("enumeration"), "generator": d.get("generator"), "source_gate": (d.get("gate") or {}).get("eligible"),
                  "stages": {"proposed": True, "deterministic_verification": True, "mutation_qualification": q.get("status", "qualified"),
                             "mutation_log_present": mut is not None}})
items.sort(key=lambda x: x["checkpoint_id"])
man = {"version": "manifest/2", "label": label, "manifest_id": "MAN-" + H(items)[:16], "validator_code_commit": commit, "items": items,
       "n": len(items), "source_export": str(src)}
out.write_text(json.dumps(man, indent=1, ensure_ascii=False))
print(man["manifest_id"], man["n"])
