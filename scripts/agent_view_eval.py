"""Calibrate the agent-view verifier on stored traces with KNOWN status: the reviewed Q1 leak (complaint/A E23) must be
found; eligible Method C traces estimate the false-positive rate. Writes per-trace results incrementally.
Usage: python scripts/agent_view_eval.py <out_dir> <record.json> [...]"""
import asyncio, json, sys
from pathlib import Path
from zen.providers.base import make_client
from zen.schemas.trace import Trace
from zen.validation.agent_view import verify

out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
cl = make_client("litellm-gemini-3.7-flash", ledger_path=out / "api_ledger.jsonl", cache=False)


async def main():
    sem = asyncio.Semaphore(4)
    async def one(f):
        async with sem:
            r = json.loads(Path(f).read_text()); t = Trace.model_validate(r["trace"])
            v = await verify(t, cl)
            with open(out / "results.jsonl", "a", encoding="utf-8") as fh:
                fh.write(json.dumps({"record": f, **v}, ensure_ascii=False) + "\n")
            print(Path(f).parent.name, Path(f).stem, "steps", v["steps_checked"], "customer_fact", [(x["event_id"], x.get("element", "")[:60]) for x in v["customer_fact_defects"]],
                  "business", sum(1 for x in v["findings"] if x.get("kind") == "business_fact"), flush=True)
    await asyncio.gather(*(one(f) for f in sys.argv[2:]))
asyncio.run(main())
