"""Execute a real candidate model on a run's (mutation-verified) checkpoints and score it with the production evaluator.
Each checkpoint restores its own boundary sandbox snapshot (fresh per execution); tool_rollout checkpoints execute the
candidate's tool calls, single_response checkpoints judge them without execution. Writes aggregates only.
Usage: python scripts/candidate_eval.py <run> <candidate_profile> <judge_profile> <out_dir>"""
import asyncio, collections, json, sys
from pathlib import Path
from zen.evaluation.evaluator import evaluate
from zen.evaluation.mutation import checkpoints_for_run
from zen.execution.runner import run_checkpoint
from zen.providers.base import make_client

name, cand, judge_p, out = sys.argv[1:5]; out = Path(out); out.mkdir(parents=True, exist_ok=True)
cl = make_client(cand, ledger_path=out / "ledger.jsonl", cache=False); jd = make_client(judge_p, ledger_path=out / "ledger.jsonl", cache=False)
items = checkpoints_for_run(name)


async def one(cp):
    rec = await run_checkpoint(cp, cl, benchmark_version=f"{name}-smoke", candidate_label=cand)
    ev = await evaluate(cp, rec, jd)
    return {"checkpoint_id": cp.checkpoint_id, "scope": cp.execution_scope, "language": cp.language,
            "sandbox_restored_from_boundary": True, "candidate_error": rec.error,
            "tool_calls": [{"name": t.name, "executed": t.result is not None or t.error is not None, "valid_schema": t.valid_schema} for t in rec.tool_invocations],
            "state_changed": bool(cp.execution_scope == "tool_rollout" and rec.final_state != {k: v for k, v in cp.sandbox_snapshot["state"].items() if not k.startswith("_")}),
            "results": [{"sub_axis": r.sub_axis_id, "verdict": r.verdict, "method": r.method, "provisional": r.provisional} for r in ev.results]}

res = asyncio.run(asyncio.gather(*(one(cp) for cp, _ in items)))
summ = collections.Counter(r["verdict"] for x in res for r in x["results"])
rep = {"run": name, "candidate": cand, "judge": judge_p, "checkpoints": len(res), "verdicts": dict(summ),
       "candidate_errors": sum(bool(x["candidate_error"]) for x in res), "rollout_checkpoints": sum(x["scope"] == "tool_rollout" for x in res),
       "rollouts_with_executed_tools": sum(any(t["executed"] for t in x["tool_calls"]) for x in res if x["scope"] == "tool_rollout"),
       "results": res}
(out / "REPORT.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1))
print(json.dumps({k: v for k, v in rep.items() if k != "results"}, indent=1))
