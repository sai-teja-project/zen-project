"""Authoritative POC manifest: every attempt -> global record id (run/record) and legacy trace id -> conversation
present -> automated acceptance -> quarantine -> downstream processing -> qualified items (content-bound item_key) ->
eligibility decision (fail-closed) -> every candidate execution. Counts are recomputed from records, never typed in.
Usage: python scripts/poc_manifest.py <experiments_root> <out.json> <run> [<run> ...]"""
import collections, json, sys
from pathlib import Path

from zen.simulation.audit import eligible, identity_audit

root, outp, runs = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]
D = root / "downstream-poc"
Q = set(json.loads((D / "QUARANTINE.json").read_text())["traces"]) if (D / "QUARANTINE.json").exists() else set()
attempts = []
for run in runs:
    man = json.loads((root / run / "MANIFEST.json").read_text()) if (root / run / "MANIFEST.json").exists() else {"calls": []}
    acc = {(c["situation"], c["method"], c.get("attempt", 1)): c for c in man["calls"]}
    for f in sorted((root / run).glob("SIT-*__*__a*.json")):
        r = json.loads(f.read_text()); t = r.get("trace") or {}
        sid, m, a = f.stem.split("__"); a = int(a[1:])
        ev = t.get("events", [])
        conv = any(e["type"] in ("customer_speech", "agent_generated") for e in ev)
        c = acc.get((sid, m, a)) or {}
        gid = f"{run}/{f.stem}"
        attempts.append({"record_id": gid, "run": run, "situation": sid, "method": m, "attempt": a, "status": r["status"],
                         "trace_id": t.get("trace_id"), "conversation_present": conv,
                         "effective_status": r["status"] if conv or r["status"] != "realised" else "failed_no_conversation",
                         "validation_errors": (r.get("validation") or {}).get("errors"),
                         "automated_accepted": (c.get("automated_acceptance") or {}).get("accepted"),
                         "quarantined": gid in Q, "downstream_file": None, "items": []})
by_id = {x["record_id"]: x for x in attempts}
src = {}
for f in sorted(D.glob("*__downstream.json")):
    n = f.name.split("__"); gid = n[0] + "/" + "__".join(n[1:4])
    d = json.loads(f.read_text())
    if gid in by_id:
        by_id[gid]["downstream_file"] = f.name
        by_id[gid]["downstream"] = {"proposed": len(d["discovery"].get("proposed", [])), "verified": len(d["discovery"].get("verified", [])),
                                    "qualified": len(d["hardened"].get("verified", []))}
    for c in d["checkpoints"]:
        src[c["item_key"]] = gid
allc = [json.loads(l) for l in (D / "qualified_checkpoints.jsonl").read_text().splitlines() if l.strip()]
orphans = [c for c in allc if c["hidden"]["qualification"]["item_key"] not in src]
mapped = [c for c in allc if c["hidden"]["qualification"]["item_key"] in src]
EX = json.loads((D / "ITEM_EXCLUSIONS.json").read_text()) if (D / "ITEM_EXCLUSIONS.json").exists() else {"excluded": {}, "flagged_retained": {}}
keep, drop = eligible(mapped, src, Q, EX["excluded"])
keepk = {c["hidden"]["qualification"]["item_key"] for c in keep}
cand = collections.defaultdict(list)
for d_ in sorted(root.glob("candidate-eval-poc*")):
    valid = "ABORTED" not in d_.name
    for rf in d_.glob("results__*.json"):
        for x in json.loads(rf.read_text()):
            if x.get("item_key"):
                cand[x["item_key"]].append({"run": d_.name, "valid_run": valid, "candidate": rf.stem.split("__", 1)[1],
                                            "verdicts": [(r["sub_axis"], r["verdict"]) for r in x.get("results", [])]})
for c in mapped:
    k = c["hidden"]["qualification"]["item_key"]
    sub = c["hidden"].get("sub_axis_id") or next((a.get("sub_axis_id") for a in [c["hidden"].get("qualification") or {}] if a), None)
    by_id[src[k]]["items"].append({"item_key": k, "checkpoint_id": c["checkpoint_id"], "boundary": c["boundary_event_id"],
                                   "sub_axes": sorted({a.sub_axis_id if hasattr(a, "sub_axis_id") else a.get("sub_axis_id") for a in c["hidden"].get("assertions", [])} - {None}),
                                   "eligible": k in keepk, "exclusion": next((x["reason"] for x in drop if x["item_key"] == k), None),
                                   "flag": EX.get("flagged_retained", {}).get(k), "candidate_runs": cand.get(k, [])})
ledgers = [p for p in root.glob("*/api_ledger.jsonl")]
cnt = collections.Counter()
for x in attempts:
    cnt["attempts"] += 1; cnt["with_trace"] += bool(x["trace_id"]); cnt["with_conversation"] += x["conversation_present"]
    cnt["downstream_processed"] += bool(x["downstream_file"]); cnt["quarantined_traces"] += x["quarantined"]
    cnt["automated_accepted"] += bool(x["automated_accepted"])
cnt.update({"qualified_lines": len(allc), "orphan_items": len(orphans), "mapped_items": len(mapped), "eligible_items": len(keep),
            "excluded_items": len(drop), "candidate_item_executions_valid": sum(len([r for r in v if r["valid_run"]]) for k, v in cand.items() if k in keepk)})
tid = collections.Counter(x["trace_id"] for x in attempts if x["trace_id"])
out = {"generated_by": "scripts/poc_manifest.py", "runs": runs, "counts": dict(cnt),
       "legacy_trace_id_collisions": {k: [x["record_id"] for x in attempts if x["trace_id"] == k] for k, n in tid.items() if n > 1},
       "orphan_items": [{"item_key": c["hidden"]["qualification"]["item_key"], "parent_trace_id": c["parent_trace_id"],
                         "reason": "written by an aborted sequential downstream pass; no per-record file carries it"} for c in orphans],
       "exclusions": drop, "identity_audit": identity_audit(ledgers), "attempts": attempts}
outp.write_text(json.dumps(out, indent=1, default=str)); print(json.dumps(out["counts"], indent=1)); print("collisions:", len(out["legacy_trace_id_collisions"]))
