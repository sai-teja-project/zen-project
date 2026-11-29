"""Diagnostic-target realisation over all datasets -> data/experiments/targets/target_realisation.{json,md}."""
import collections, glob, json
from pathlib import Path
from zen.evaluation.targets import check
from zen.schemas.trace import Trace
from zen.storage.store import read_jsonl
disc = {}
for f in glob.glob("data/experiments/discovery/*.json"):
    try:
        for x in json.load(open(f)):
            disc[x["trace_id"]] = {v["sub_axis_id"] for v in x["verified"]}
    except Exception:
        pass
rows, agg = [], collections.Counter()
for d in sorted(glob.glob("data/datasets/*/configs.jsonl")):
    ds = d.split("/")[2]; cfg = {json.loads(l)["config_id"]: json.loads(l) for l in open(d)}
    p = Path(f"data/datasets/{ds}/traces/validated.jsonl")
    if not p.exists():
        continue
    for t in read_jsonl(p, Trace):
        c = cfg.get(t.provenance.config_id, {})
        if c.get("mode") != "diagnostic":
            continue
        for tv in c.get("target_variants") or []:
            r = check(t, tv, disc.get(t.trace_id)); agg[r["status"]] += 1
            rows.append({"dataset": ds, "trace_id": t.trace_id, "language": t.language, **r})
out = Path("data/experiments/targets"); out.mkdir(parents=True, exist_ok=True)
json.dump(rows, open(out / "target_realisation.json", "w"), ensure_ascii=False, indent=1)
L = ["# Diagnostic-target realisation (deterministic + discovery)\n", f"Totals: {dict(agg)}. A target counts towards coverage only when `realised`.\n",
     "| dataset | trace | lang | target | status | evidence / reason |", "|---|---|---|---|---|---|"]
L += [f"| {r['dataset']} | {r['trace_id']} | {r['language']} | {r['target']} | {r['status']} | {'; '.join(r['evidence'][:2]) or r['why']} |" for r in rows]
(out / "TARGET_REALISATION.md").write_text("\n".join(L) + "\n")
print(dict(agg))
for r in rows:
    if r["trace_id"] in ("TR-2026722a8798", "TR-8e678930ac87"):
        print(r["dataset"], r["trace_id"], r["target"], r["status"], r["evidence"][:1])
