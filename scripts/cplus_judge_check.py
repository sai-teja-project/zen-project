"""Judge agreement: stored per_item (reasoning off) verdicts vs fresh per_candidate (no reasoning cap) on the batch's tested items.
Needs the governor. Usage: cplus_judge_check.py <batch dir> <out dir> [max items]"""
import asyncio, json, os, sys
from pathlib import Path

os.environ["ZEN_JUDGE_MODE"] = "per_candidate"; os.environ["ZEN_REASONING_BUDGET"] = "0"
from zen.evaluation.evaluator import evaluate
from zen.evaluation.mutation import _record
from zen.providers import governor
from zen.providers.base import BudgetExhausted, make_client
from zen.schemas.checkpoint import Checkpoint

B, OUT = Path(sys.argv[1]), Path(sys.argv[2]); N = int(sys.argv[3]) if len(sys.argv) > 3 else 12
if not governor.enabled():
    sys.exit("governor required")


async def main():
    jobs = []
    for d in sorted(B.glob("calls/*/downstream")):
        logs = {}
        for f in d.glob("*downstream.json"):
            j = json.loads(f.read_text())
            for m in (j.get("hardened") or {}).get("mutation_log", []):
                h = [x for x in m.get("history") or [] if x.get("rows")]
                if h:
                    logs[(m["boundary"], m["sub_axis"])] = h[-1]
        q = d / "qualified_checkpoints.jsonl"
        for l in q.read_text().splitlines() if q.exists() else []:
            cp = Checkpoint.model_validate_json(l); h = logs.get((cp.boundary_event_id, cp.hidden.applicable_sub_axis_ids[0]))
            if h:
                jobs.append((d.parent.name, cp, h))
    import random
    random.Random(7).shuffle(jobs); rows = []; stop = None
    judge = make_client("litellm-gemini-3.7-flash", ledger_path=OUT / "api_ledger.jsonl", cache=False)
    for call, cp, h in jobs[:N]:
        sid = cp.hidden.applicable_sub_axis_ids[0]; R = [r for r in h["rows"] if r["sub_axis"] == sid]
        async def one(c, r):
            ev = await evaluate(cp, _record(cp, c), judge)
            res = next(x for x in ev.results if x.sub_axis_id == sid)
            return {"call": call, "item": cp.checkpoint_id, "sub_axis": sid, "kind": c["kind"], "expected": c["expected"], "per_item": r["got"], "per_candidate": res.verdict, "semantic": "semantic" in res.method}
        try:
            rows += await asyncio.gather(*(one(c, r) for c, r in zip(h["candidates"], R)))
        except BudgetExhausted as e:
            stop = str(e); break
    s = [r for r in rows if r["semantic"]]
    out = {"items": len({r["item"] for r in rows}), "answers": len(rows), "answers_needing_judge": len(s), "agree_judge_answers": sum(r["per_item"] == r["per_candidate"] for r in s),
           "both_match_expected": sum(r["per_item"] == r["expected"] == r["per_candidate"] for r in s), "disagreements": [r for r in s if r["per_item"] != r["per_candidate"]], "stopped": stop,
           "bias": "items are only the QUALIFIED ones, so the per_item verdicts already matched expectations; this measures agreement on easy items, not on rejected ones"}
    (OUT / "JUDGE_AGREEMENT.json").write_text(json.dumps(out, indent=1)); print({k: v for k, v in out.items() if k != "disagreements"})
asyncio.run(main())
