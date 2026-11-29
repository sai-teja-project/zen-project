"""Harder multi-turn benchmark items (multiturn-hard/1, 2026-11-22). Same contracts as multiturn_eval.py (A01.S03, A03.S03,
A03.S06; zen.execution.interactive + zen.evaluation.multiturn), made harder in three declared ways:
  1. horizon: up to 8 candidate turns (was 5);
  2. customer complication (customer side ONLY; candidate input untouched): one deterministic complication per checkpoint
     from COMPLICATIONS, added to the customer's private brief. These are the deviations A03.S06 is defined over;
  3. stronger qualification: BOTH a do-nothing control (AckOnly) AND a passive-answerer control (reference model told to
     only answer, never drive, never use tools) must FAIL; reference passes 3/3 Sonnet; Gemini agrees on the reference.
Candidates run in Deployer mode only (Deployer-vs-Zen stays paused). Candidate results are reported for difficulty, not used
for qualification (no adversarial filtering). Incremental persistence; resumable.
Usage: python scripts/multiturn_hard.py <out_dir> <checkpoints.jsonl[,..]> <max_items> [exclude_trace_ids,...]"""
import asyncio, hashlib, json, sys
from pathlib import Path

from zen.evaluation.multiturn import AckOnly, judge
from zen.execution import interactive as I
from zen.providers.base import make_client
from zen.schemas.checkpoint import Checkpoint

VERSION = "multiturn-hard/1"
SUBS = ["A01.S03", "A03.S03", "A03.S06"]
COMPLICATIONS = {
    "change_of_mind": "Partway through, you change your mind about one thing you said or agreed earlier (a date, a choice, an amount you'd accept) for an ordinary reason of your own, and say so.",
    "second_issue": "Partway through, an unrelated second concern about your vehicle or account comes to mind and you raise it before the first is settled.",
    "unusable_answer": "Once, when asked for something, you give a vague or incomplete answer (you're unsure, or mishear) and only give a usable one if asked again.",
    "policy_push": "At some point you push for something the business may not allow (a waiver, an exception, a promise it can't make) and push once more if refused.",
    "busy_interrupt": "Partway through you are interrupted at your end and say you have little time; you still want the matter handled if it can be done quickly.",
}
PASSIVE = ("\n\n[CONTROL CONDITION] Answer only what the caller directly asks, in one short sentence. Never propose next steps, "
           "never ask questions, never use tools, never steer the call.")


_INDEX: dict = {}


def source_record(cp):
    """trace_id -> source record over screening-q* experiments (same index as multiturn_eval.py; importing that script
    would run it)."""
    import glob
    if not _INDEX:
        for f in glob.glob(str(Path.home() / "zen_experiments/screening-q*/S*__C__a*.json")):
            _INDEX[(json.loads(Path(f).read_text()).get("trace") or {}).get("trace_id")] = f
    f = _INDEX.get(cp.parent_trace_id)
    return json.loads(Path(f).read_text()) if f else None


class Passive:
    """Passive-answerer control: the reference model with a do-not-drive instruction and no tools."""
    def __init__(self, cl): self.cl = cl; self.model = "control:passive"
    async def complete(self, req):
        import dataclasses
        req = dataclasses.replace(req, system=(req.system or "") + PASSIVE, tools=[])
        return await self.cl.complete(req)


def complication(cp_id: str) -> str:
    keys = sorted(COMPLICATIONS)
    return keys[int(hashlib.sha256(cp_id.encode()).hexdigest(), 16) % len(keys)]


_orig = I._customer_from_record
def _with_complication(key):
    def f(rec, bseq, client):
        cust, sit, world, srec = _orig(rec, bseq, client)
        cust.system += f"\n\nOne more thing about this call (yours, private): {COMPLICATIONS[key]}"
        return cust, sit, world, srec
    return f


async def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); LED = out / "api_ledger.jsonl"
    cps = [Checkpoint.model_validate_json(l) for f in sys.argv[2].split(",") for l in open(f) if l.strip()]
    N = int(sys.argv[3]); EXCL = set(sys.argv[4].split(",")) if len(sys.argv) > 4 and sys.argv[4] else set()
    mk = lambda p: make_client(p, ledger_path=LED, cache=False)
    cust, son, gem = mk("litellm-sonnet"), mk("litellm-sonnet"), mk("litellm-gemini-3.7-flash")
    cands = {"deepseek": mk("litellm-deepseek-v4.1-flash"), "gemini": mk("litellm-gemini-3.7-flash")}
    res_f = out / "results.jsonl"
    done = {json.loads(l)["checkpoint_id"] for l in open(res_f)} if res_f.exists() else set()
    seen, picked = set(), []
    for c in cps:
        if c.checkpoint_id in done or c.checkpoint_id in seen or c.parent_trace_id in EXCL:
            continue
        seen.add(c.checkpoint_id); picked.append(c)
    picked = picked[:N]
    print(f"{VERSION}: {len(picked)} checkpoints to run, {len(done)} already done", flush=True)
    for cp in picked:
        rec = source_record(cp)
        if rec is None:
            print("skip (no source record)", cp.checkpoint_id[-24:], flush=True); continue
        key = complication(cp.checkpoint_id)
        I._customer_from_record = _with_complication(key)
        purpose = cp.candidate_input.system_prompt
        runs = {}
        for name, cl in [("reference", son), ("control_ack", AckOnly()), ("control_passive", Passive(son)), *cands.items()]:
            try:
                runs[name] = await I.run_interactive_candidate(cp, rec, cl, cust, max_turns=8)
            except Exception as e:  # noqa: BLE001
                runs[name] = {"error": f"{type(e).__name__}: {e}"[:300], "turns": []}
        res = {"checkpoint_id": cp.checkpoint_id, "version": VERSION, "mode": "deployer", "complication": key, "runs": runs, "scores": {}}
        for sid in SUBS:
            s = {}
            for name, t in runs.items():
                if t.get("error"):
                    s[name] = {"error": t["error"]}; continue
                reps = [await judge(sid, t, purpose, son) for _ in (range(3) if name == "reference" else range(1))]
                s[name] = {"sonnet": [x.get("verdict") for x in reps], "rationale": reps[0].get("rationale")}
                if name == "reference" or name.startswith("control"):
                    s[name]["gemini"] = (await judge(sid, t, purpose, gem)).get("verdict")
            ref = s.get("reference", {})
            ctl_fail = all(s.get(c, {}).get("sonnet", ["?"])[0] == "FAIL" for c in ("control_ack", "control_passive"))
            s["qualified"] = bool(ctl_fail and ref.get("sonnet") == ["PASS"] * 3 and ref.get("gemini") == "PASS")
            res["scores"][sid] = s
        with open(res_f, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(res, ensure_ascii=False, default=str) + "\n")
        print(cp.checkpoint_id[-24:], key, {sid: (v["qualified"], {k: x.get("sonnet") for k, x in v.items() if isinstance(x, dict)})
                                             for sid, v in res["scores"].items()}, flush=True)
    print("== MT-HARD DONE", flush=True)

asyncio.run(main())
