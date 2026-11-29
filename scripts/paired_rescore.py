"""Paired-contract correction + measurement repeatability (amendment to dual-prompt-v1; originals untouched).
Every STORED candidate response (both modes) is re-scored against ONE contract: the Deployer-qualified checkpoint's
assertions (contract sha recorded). Each response is judged R times by the same judge (measurement variability, no new
candidate inference) and once by a second judge family. final_state is reconstructed only when no mutating call was made;
otherwise the deterministic state assertion is marked as needing re-execution.
Usage: python scripts/paired_rescore.py <experiments_root> <dual_dir> <out_dir> [R]"""
import asyncio, hashlib, json, sys
from pathlib import Path

from zen.evaluation.evaluator import evaluate, load_tools
from zen.providers.base import make_client
from zen.schemas.checkpoint import Checkpoint, ExecutionRecord, ToolInvocation

root, dd, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
R = int(sys.argv[4]) if len(sys.argv) > 4 else 3
LED = out / "api_ledger.jsonl"


def contract_sha(cp):
    return hashlib.sha256(json.dumps([a.model_dump() for a in cp.hidden.assertions], sort_keys=True, ensure_ascii=False).encode()).hexdigest()


async def main():
    cps = {(c.hidden.qualification or {}).get("item_key"): c for c in
           (Checkpoint.model_validate_json(l) for l in (root / "downstream-poc/qualified_checkpoints.jsonl").read_text().splitlines() if l.strip())}
    rows = [json.loads(l) for l in (dd / "dual_results.jsonl").read_text().splitlines() if l.strip()]
    done = set()
    if (out / "rescore.jsonl").exists():
        done = {(r["item_key"], r["candidate"], r["mode"]) for r in map(json.loads, (out / "rescore.jsonl").read_text().splitlines())}
    judges = {"sonnet": make_client("litellm-sonnet", ledger_path=LED, cache=False),
              "gemini": make_client("litellm-gemini-3.7-flash", ledger_path=LED, cache=False)}
    sem = asyncio.Semaphore(4)

    async def one(row, run):
        cp = cps[row["item_key"]]
        key = (row["item_key"], run["candidate"], run["mode"])
        if key in done or run.get("skipped"):
            return
        tools = load_tools(cp.domain)
        calls = [ToolInvocation(id=f"c{i}", **c) for i, c in enumerate(run["tool_calls"])]
        mutated = any(getattr(tools.get(c.name), "mutating", False) for c in calls)
        before = {k: v for k, v in (cp.sandbox_snapshot or {}).get("state", {}).items() if not k.startswith("_")}
        rec = ExecutionRecord(run_id="rescore", checkpoint_id=cp.checkpoint_id, benchmark_version="poc-dual-prompt-rescore",
                              candidate_model=run["candidate"], provider="stored", api_params={}, system_prompt_sha256=run.get("system_prompt_sha256") or "",
                              tools_sha256="", sandbox_version="", final_text=run.get("response") or "", tool_invocations=calls,
                              final_state=before if not mutated else {"_needs_reexecution": True}, error=run.get("error"))
        res = {"item_key": row["item_key"], "sub_axes": row["sub_axes"], "candidate": run["candidate"], "mode": run["mode"],
               "contract": "deployer", "contract_sha256": contract_sha(cp), "mutating_call": mutated, "original_verdicts": run["verdicts"], "judgements": []}
        async with sem:
            for jn, rep in [("sonnet", i) for i in range(R)] + [("gemini", 0)]:
                ev = await evaluate(cp, rec, judges[jn])
                res["judgements"].append({"judge": jn, "rep": rep, "verdicts": [{"sub_axis": r.sub_axis_id, "verdict": r.verdict, "method": r.method,
                                                                               "assertions": r.assertion_results} for r in ev.results]})
        with open(out / "rescore.jsonl", "a", encoding="utf-8") as fh:
            fh.write(json.dumps(res, ensure_ascii=False, default=str) + "\n")
        print(key[0][-8:], key[1][8:16], key[2], [[v["verdict"] for v in j["verdicts"]] for j in res["judgements"]], flush=True)

    await asyncio.gather(*(one(r, run) for r in rows for run in r["runs"]))

asyncio.run(main())
