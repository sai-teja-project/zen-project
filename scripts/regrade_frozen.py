"""Re-grade FROZEN candidate responses (2026-11-23): separates grader instability from candidate-response instability.
For each regradable item (stored candidate response + checkpoint): R repeats with the ORIGINAL judge (Sonnet) and one
independent adjudication (Gemini) on the identical response. All verdicts and rationales are kept. No candidate is run.
Usage: regrade_frozen.py <REGRADE_SET.json> <out_dir> <repeats>"""
import asyncio, glob, json, sys
from pathlib import Path

from zen.evaluation.evaluator import evaluate
from zen.providers.base import make_client
from zen.schemas.checkpoint import Checkpoint, ExecutionRecord, ToolInvocation

E = Path.home() / "zen_experiments"


async def main():
    S = json.loads(Path(sys.argv[1]).read_text()); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); R = int(sys.argv[3])
    led = out / "api_ledger.jsonl"
    son, gem = make_client("litellm-sonnet", ledger_path=led, cache=False), make_client("litellm-gemini-3.7-flash", ledger_path=led, cache=False)
    cps = {}
    for f in glob.glob(str(E / "**/*checkpoints*.jsonl"), recursive=True):
        for l in open(f):
            try:
                c = json.loads(l)
            except Exception:  # noqa: BLE001
                continue
            if "checkpoint_id" in c and "candidate_input" in c:
                cps.setdefault(c["checkpoint_id"], c)
    stored = {}
    for f in [E / "candidate-eval-poc/results__litellm-deepseek-v4.1-flash.json", E / "candidate-eval-poc/results__litellm-gemini-3.7-flash.json"] + \
             [Path(x) for x in glob.glob(str(E / "candidate-eval-poc-part2/results__*.json"))]:
        cand = f.name.split("__")[1].replace(".json", "")
        for x in json.loads(f.read_text()):
            stored[(x["checkpoint_id"], cand)] = x
    rows = []
    for cid, sa in S["regradable"]:
        cp = Checkpoint.model_validate(cps[cid])
        for (c2, cand), x in stored.items():
            if c2 != cid:
                continue
            rec = ExecutionRecord(run_id="regrade", checkpoint_id=cid, benchmark_version="regrade", candidate_model=cand, provider="stored",
                                  api_params={}, system_prompt_sha256="", tools_sha256="", sandbox_version="", final_text=x.get("response_text") or "",
                                  tool_invocations=[ToolInvocation(id=f"t{i}", name=t["name"], arguments=t.get("arguments") or {}, result=t.get("result"),
                                                                   error=t.get("error")) for i, t in enumerate(x.get("tool_calls") or [])],
                                  error=x.get("candidate_error"))
            orig = next((r for r in x.get("results", []) if r["sub_axis"] == sa), {})
            reps = []
            for k in range(R):
                ev = await evaluate(cp, rec, son)
                reps += [{"judge": "sonnet", "k": k, "verdict": r.verdict, "rationale": r.rationale} for r in ev.results if r.sub_axis_id == sa]
            ev = await evaluate(cp, rec, gem)
            adj = [{"judge": "gemini", "verdict": r.verdict, "rationale": r.rationale} for r in ev.results if r.sub_axis_id == sa]
            rows.append({"checkpoint_id": cid, "sub_axis": sa, "candidate": cand, "original": {"verdict": orig.get("verdict"), "rationale": orig.get("rationale")},
                         "regrades": reps, "adjudication": adj})
            print(cid[-20:], sa, cand.split("-")[1], orig.get("verdict"), "->", [r["verdict"] for r in reps], "| gemini", [a["verdict"] for a in adj], flush=True)
    (out / "REGRADE.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    print("== REGRADE DONE", flush=True)

asyncio.run(main())
