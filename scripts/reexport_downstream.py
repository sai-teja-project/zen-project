"""Offline re-export (amendment) of qualified checkpoints from stored downstream evidence under the CURRENT validator
(no model calls). Used when a validator false positive is fixed after a run. Writes <new_out>/qualified_checkpoints.jsonl
and REEXPORT.json (per record: old gate, new gate, exported). Usage: reexport_downstream.py <downstream_dir> <new_out> <reason>"""
import json, sys
from pathlib import Path
from zen.evaluation.identity import checkpoint_for, item_key
from zen.schemas.trace import Trace
from zen.simulation.audit import trace_gate
from zen.simulation.situation import build, load, situations_dir
src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); rep = []
qf = out / "qualified_checkpoints.jsonl"; qf.write_text("")
for f in sorted(src.glob("*__downstream.json")):
    d = json.loads(f.read_text()); rec = json.loads(Path(d["record"]).read_text())
    t = Trace.model_validate(rec["trace"]); w = build(load(situations_dir() / f"{rec['situation_id']}.yaml"))
    gate = trace_gate(rec, d.get("agent_view")); n = 0
    for p in ([] if not gate["eligible"] else d["hardened"].get("verified", [])):
        q = p.get("qualification") or {}; c = checkpoint_for(t, w, p)
        if c is not None and q.get("item_key") == item_key(c, {**p, "opportunity_id": q.get("opportunity_id")}):
            full = c.model_copy(update={"checkpoint_id": f"{t.trace_id}-{q['opportunity_id']}",
                                        "hidden": c.hidden.model_copy(update={"qualification": {**q, "export_item_key": q["item_key"],
                                            **({"clean_counterpart": __import__("zen.evaluation.discovery", fromlist=["x"]).clean_counterpart(t, p["boundary_event_id"])}
                                               if p["sub_axis_id"] == "A04.S01" else {})}})})
            with open(qf, "a", encoding="utf-8") as fh:
                fh.write(full.model_dump_json() + "\n")
            n += 1
    rep.append({"record": Path(d["record"]).name, "old_gate": d["source_gate"], "new_gate": gate, "exported": n,
                "qualified_before_gate": len(d["hardened"].get("verified", []))})
(out / "REEXPORT.json").write_text(json.dumps({"reason": sys.argv[3], "source": str(src), "records": rep}, indent=1, default=str))
for r in rep:
    print(r["record"][:13], r["qualified_before_gate"], "->", r["exported"], "old:", r["old_gate"]["reasons"], "new:", r["new_gate"]["reasons"])
