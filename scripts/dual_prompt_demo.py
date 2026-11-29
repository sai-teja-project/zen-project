"""Dual-prompt (Deployer vs Zen) qualification + paired candidate evaluation on the eligible POC checkpoints.
- Deployer prompt: the authentic trace prompt (checkpoint as qualified). Zen prompt: built from the same configuration.
- Zen qualification is run independently (harden/4 on the trace with the Zen system prompt); never assumed.
- Candidates run in both modes with the SAME history, tools, sandbox snapshot (restored per run) and limits.
Incremental persistence; exact prompts/sha and served models recorded.
Usage: python scripts/dual_prompt_demo.py <experiments_root> <out_dir> [--smoke]"""
import asyncio, json, sys
from pathlib import Path

from zen.evaluation.evaluator import evaluate
from zen.evaluation.harden import harden_entry
from zen.evaluation.identity import checkpoint_for
from zen.evaluation.prompt_modes import annotate, in_mode, prompts_for
from zen.execution.runner import run_checkpoint
from zen.providers.base import make_client
from zen.schemas.checkpoint import Checkpoint
from zen.schemas.trace import Trace
from zen.simulation.situation import build, load, situations_dir

root, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
SMOKE = "--smoke" in sys.argv
LED = out / "api_ledger.jsonl"
CANDS = ["litellm-deepseek-v4.1-flash", "litellm-gemini-3.7-flash"]


def persist(name, obj):
    with open(out / name, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(obj, ensure_ascii=False, default=str) + "\n")


async def main():
    M = json.loads((root / "poc-coverage/POC_MANIFEST.json").read_text())
    elig = {i["item_key"]: (a["record_id"], i) for a in M["attempts"] for i in a["items"] if i["eligible"]}
    cps = [Checkpoint.model_validate_json(l) for l in (root / "downstream-poc/qualified_checkpoints.jsonl").read_text().splitlines() if l.strip()]
    cps = [c for c in cps if (c.hidden.qualification or {}).get("item_key") in elig]
    if SMOKE:
        cps = cps[:1]
    gen = make_client("litellm-sonnet", ledger_path=LED, cache=False)
    gem = make_client("litellm-gemini-3.7-flash", ledger_path=LED, cache=False)
    judge = make_client("litellm-sonnet", ledger_path=LED, cache=False)
    cands = {c: make_client(c, ledger_path=LED, cache=False) for c in CANDS}
    sem = asyncio.Semaphore(4)

    async def one(cp):
        async with sem:
            key = cp.hidden.qualification["item_key"]; rid, item = elig[key]
            rec = json.loads((root / f"{rid}.json").read_text())
            t = Trace.model_validate(rec["trace"]); sit = load(situations_dir() / f"{rec['situation_id']}.yaml"); w = build(sit)
            cpa = annotate(cp, t); pm = prompts_for(t)
            # the qualified opportunity (from the per-record downstream evidence)
            ds = json.loads((root / "downstream-poc" / f"{rid.split('/')[0]}__{rid.split('/')[1]}__downstream.json").read_text())
            opp = next(p for p in ds["hardened"]["verified"] if (p.get("qualification") or {}).get("item_key") == key)
            opp_clean = {k: v for k, v in opp.items() if k not in ("qualification", "problems")}
            # ---- Zen qualification (independent)
            tz = t.model_copy(update={"agent_system_prompt": pm["zen"]["text"]})
            hz = await harden_entry(tz, w, {"verified": [opp_clean]}, gen, gem, gem)
            zen_q = bool(hz["verified"])
            zcp = None
            if zen_q:
                pz = hz["verified"][0]
                zcp = checkpoint_for(tz, w, pz)
                if zcp is not None:
                    zcp = zcp.model_copy(update={"checkpoint_id": cp.checkpoint_id + "@zen", "hidden": zcp.hidden.model_copy(update={"qualification": pz.get("qualification")})})
            app = cpa.mode_applicability
            row = {"item_key": key, "record": rid, "boundary": cp.boundary_event_id, "sub_axes": app["sub_axes"],
                   "prompt_identity": {m: {k: v for k, v in pm[m].items() if k != "text"} for m in ("deployer", "zen")},
                   "zen_omitted_components": [c["id"] for c in pm["components"] if not c["in_zen"]],
                   "applicability": app, "deployer_qualified": True, "zen_qualified": zen_q and zcp is not None,
                   "zen_qualification": {"verified": bool(hz["verified"]), "log": hz.get("mutation_log")}, "runs": []}
            for cname, cl in cands.items():
                for mode, ck in (("deployer", cp), ("zen", zcp)):
                    if ck is None or not app[mode]["applicable"]:
                        row["runs"].append({"candidate": cname, "mode": mode, "skipped": "not qualified" if ck is None else "not applicable"}); continue
                    er = await run_checkpoint(ck, cl, benchmark_version="poc-dual-prompt", candidate_label=cname)
                    ev = await evaluate(ck, er, judge)
                    row["runs"].append({"candidate": cname, "mode": mode, "system_prompt_sha256": er.system_prompt_sha256, "error": er.error,
                                        "response": er.final_text, "tool_calls": [{"name": x.name, "arguments": x.arguments, "result": x.result, "error": x.error} for x in er.tool_invocations],
                                        "verdicts": [{"sub_axis": r.sub_axis_id, "verdict": r.verdict, "method": r.method, "rationale": r.rationale} for r in ev.results]})
            persist("dual_results.jsonl", row)
            print(key[-8:], "zen_qualified", row["zen_qualified"], [(r["candidate"][8:16], r["mode"], [v["verdict"] for v in r.get("verdicts", [])] or r.get("skipped")) for r in row["runs"]])

    await asyncio.gather(*(one(c) for c in cps))

asyncio.run(main())
