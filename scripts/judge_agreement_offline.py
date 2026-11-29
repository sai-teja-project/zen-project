"""Prepare the per_item vs per_candidate judge agreement set from STORED judgments. Inputs only; sends nothing.
Each line: the per_item request (system, user), the answer-id map, and the stored per_candidate verdict per answer. The paid
comparison needs owner approval. Output holds synthetic call text, so it is written 0600 outside the repo.
Usage: judge_agreement_offline.py <out.jsonl> <run downstream dir> [...]"""
import json, os, sys
from pathlib import Path

from zen.evaluation.evaluator import build_per_item, pending_items
from zen.evaluation.mutation import _record
from zen.schemas.checkpoint import Checkpoint

out, n, answers, skipped, unmatched = Path(sys.argv[1]), 0, 0, 0, 0
out.parent.mkdir(parents=True, exist_ok=True)
with os.fdopen(os.open(out, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as fh:
    for d in map(Path, sys.argv[2:]):
        logs = {}
        for f in sorted(d.glob("*downstream.json")):
            j = json.loads(f.read_text())
            for m in (j.get("hardened") or {}).get("mutation_log", []):
                h = [x for x in (m.get("history") or []) if x.get("rows")]
                if h:
                    logs[(j["discovery"]["trace_id"], m["boundary"], m["sub_axis"])] = h[-1]
        for l in (d / "qualified_checkpoints.jsonl").read_text().splitlines():
            cp = Checkpoint.model_validate_json(l); sub = cp.hidden.applicable_sub_axis_ids
            h = logs.get((cp.parent_trace_id, cp.boundary_event_id, sub[0]))
            if not h:
                unmatched += 1; continue
            cands = h["candidates"]; recs = [_record(cp, c) for c in cands]
            stored = [[r["got"] for r in h["rows"] if r["kind"] == c["kind"] and r["sub_axis"] == sub[0]] for c in cands]
            if any(len(x) != 1 for x in stored):        # duplicate candidate kinds: align by position
                R = [r for r in h["rows"] if r["sub_axis"] == sub[0]]
                if len(R) != len(cands):
                    skipped += 1; continue
                stored = [[r["got"]] for r in R]
            s, u, ids = build_per_item(cp, recs, cp.checkpoint_id)
            if not ids:
                skipped += 1; continue
            fh.write(json.dumps({"checkpoint_id": cp.checkpoint_id, "sub_axis": sub[0], "system": s, "user": u,
                                 "answers": {a: {"stored_per_candidate": stored[i][0], "expected": cands[i]["expected"], "criteria": [x["id"] for x in pending_items(cp, recs[i])]}
                                             for a, i in ids.items()}}, ensure_ascii=False) + "\n")
            n += 1; answers += len(ids)
print(json.dumps({"items": n, "answers_with_stored_verdicts": answers, "items_skipped": skipped, "items_without_stored_log": unmatched, "file": str(out)}))
