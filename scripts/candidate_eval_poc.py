"""Execute qualified checkpoints against real candidate LLMs with the production runner and evaluator (POC).
Each checkpoint restores its own boundary sandbox (fresh per execution; tool_rollout executes the candidate's tool
calls). Same frozen candidate input for every candidate. Stores full response + execution evidence per item.
Usage: python scripts/candidate_eval_poc.py <qualified_checkpoints.jsonl> <out_dir> <judge_profile> <candidate_profile> [...]"""
import asyncio, collections, json, sys
from pathlib import Path
from zen.evaluation.evaluator import evaluate
from zen.execution.runner import run_checkpoint
from zen.providers.base import make_client
from zen.schemas.checkpoint import Checkpoint

src, out, judge_p, cands = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4:]
out.mkdir(parents=True, exist_ok=True)
cps = [Checkpoint.model_validate_json(l) for l in src.read_text().splitlines() if l.strip()]
led = out / "api_ledger.jsonl"


async def main():
    jd = make_client(judge_p, ledger_path=led, cache=False)
    report = {"checkpoints": len(cps), "judge": judge_p, "candidates": {}}
    for cand in cands:
        cl = make_client(cand, ledger_path=led, cache=False)

        async def one(cp):
            rec = await run_checkpoint(cp, cl, benchmark_version="poc-screening", candidate_label=cand)
            ev = await evaluate(cp, rec, jd)
            return {"checkpoint_id": cp.checkpoint_id, "language": cp.language, "scope": cp.execution_scope,
                    "item_key": (cp.hidden.qualification or {}).get("item_key"), "candidate_error": rec.error,
                    "response_text": rec.final_text,
                    "tool_calls": [{"name": t.name, "arguments": t.arguments, "result": t.result, "error": t.error} for t in rec.tool_invocations],
                    "results": [{"sub_axis": r.sub_axis_id, "verdict": r.verdict, "method": r.method, "rationale": r.rationale,
                                 "provisional": r.provisional} for r in ev.results]}
        res = await asyncio.gather(*(one(cp) for cp in cps), return_exceptions=True)
        res = [r if not isinstance(r, Exception) else {"error": f"{type(r).__name__}: {r}"[:300]} for r in res]
        (out / f"results__{cand}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str))
        by_sa = collections.defaultdict(collections.Counter)
        for x in res:
            for r in x.get("results", []):
                by_sa[r["sub_axis"]][r["verdict"]] += 1
        report["candidates"][cand] = {"by_sub_axis": {k: dict(v) for k, v in sorted(by_sa.items())},
                                      "errors": sum(1 for x in res if x.get("error") or x.get("candidate_error"))}
        print(cand, json.dumps(report["candidates"][cand]))
    (out / "CANDIDATE_EVAL_REPORT.json").write_text(json.dumps(report, indent=1))

asyncio.run(main())
