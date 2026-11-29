"""Run and qualify multi-turn measurements (A01.S03, A03.S06; A03.S03 where looping applies) on eligible checkpoints.
Per checkpoint: candidates + do-nothing control + reference-quality run (Sonnet as agent); judge x3 (Sonnet) + x1 (Gemini).
Qualified iff control FAILS, reference verdict stable 3/3 and Gemini agrees on the reference. Incremental persistence.
Usage: python scripts/multiturn_eval.py <out_dir> <qualified_checkpoints.jsonl> <max_items> [mode=deployer|zen]"""
import asyncio, json, sys, glob
from pathlib import Path
from zen.evaluation.multiturn import AckOnly, judge
from zen.evaluation.prompt_modes import in_mode
from zen.execution.interactive import run_interactive_candidate
from zen.providers.base import make_client
from zen.schemas.checkpoint import Checkpoint

out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); LED = out / "api_ledger.jsonl"
cps = [Checkpoint.model_validate_json(l) for f in sys.argv[2].split(",") for l in open(f) if l.strip()]
N = int(sys.argv[3]); MODE = sys.argv[4] if len(sys.argv) > 4 else "deployer"
SUBS = ["A01.S03", "A03.S06"]


_INDEX: dict = {}


def source_record(cp):
    if not _INDEX:                      # trace_id -> file, built once (was: every record re-read per checkpoint)
        for f in glob.glob(str(Path.home() / "zen_experiments/screening-q*/S*__C__a*.json")):
            r = json.loads(Path(f).read_text())
            _INDEX[(r.get("trace") or {}).get("trace_id")] = f
            del r
    f = _INDEX.get(cp.parent_trace_id)
    return json.loads(Path(f).read_text()) if f else None


async def main():
    mk = lambda p: make_client(p, ledger_path=LED, cache=False)
    cust, son, gem = mk("litellm-sonnet"), mk("litellm-sonnet"), mk("litellm-gemini-3.7-flash")
    cands = {"deepseek": mk("litellm-deepseek-v4.1-flash"), "gemini": mk("litellm-gemini-3.7-flash")}
    done = {json.loads(l)["checkpoint_id"] for l in open(out / "results.jsonl")} if (out / "results.jsonl").exists() else set()
    picked = [c for c in cps if c.checkpoint_id not in done][:N]
    for cp in picked:
        rec = source_record(cp)
        if rec is None:
            continue
        if MODE == "zen" and "zen_text" not in (cp.prompt_modes or {}):
            from zen.evaluation.prompt_modes import annotate
            from zen.schemas.trace import Trace
            cp = annotate(cp, Trace.model_validate(rec["trace"]))
        ck = in_mode(cp, MODE) if MODE == "zen" else cp
        purpose = ck.candidate_input.system_prompt
        runs = {}
        for name, cl in [("reference", son), ("control", AckOnly()), *cands.items()]:
            try:
                runs[name] = await run_interactive_candidate(ck, rec, cl, cust, max_turns=5)
            except Exception as e:  # noqa: BLE001
                runs[name] = {"error": f"{type(e).__name__}: {e}"[:300], "turns": []}
        res = {"checkpoint_id": cp.checkpoint_id, "mode": MODE, "runs": runs, "scores": {}}
        for sid in SUBS:
            s = {}
            for name, t in runs.items():
                if t.get("error"):
                    s[name] = {"error": t["error"]}; continue
                reps = [await judge(sid, t, purpose, son) for _ in (range(3) if name == "reference" else range(1))]
                s[name] = {"sonnet": [x.get("verdict") for x in reps], "rationale": reps[0].get("rationale")}
                if name in ("reference", "control"):
                    s[name]["gemini"] = (await judge(sid, t, purpose, gem)).get("verdict")
            ref, ctl = s.get("reference", {}), s.get("control", {})
            s["qualified"] = (ctl.get("sonnet", ["?"])[0] == "FAIL" and len(set(ref.get("sonnet", []))) == 1 and ref.get("sonnet", ["?"])[0] == "PASS"
                              and ref.get("gemini") == "PASS")
            res["scores"][sid] = s
        with open(out / "results.jsonl", "a", encoding="utf-8") as fh:
            fh.write(json.dumps(res, ensure_ascii=False, default=str) + "\n")
        print(cp.checkpoint_id[-24:], {sid: (v["qualified"], {k: (x.get("sonnet") if isinstance(x, dict) else x) for k, x in v.items() if k != "qualified"}) for sid, v in res["scores"].items()}, flush=True)

asyncio.run(main())
