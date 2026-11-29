"""Multi-turn items with genuine cross-turn dependencies (multiturn-hard/2, 2026-11-22). multiturn-hard/1 stays frozen as the
baseline (27 qualified items, candidates passed 23).

Diagnosis of v1 (from its own results): items started late (the remaining task was one obvious action), candidates took the
same committed actions as the reference, and the judge read only the narrative (a duplicate send still passed). v2:
  1. EARLY boundaries: per eligible source trace, the earliest qualified checkpoint in the first 40% of the call with >=2
     mutating steps after it in the source call (the whole task remains), one per trace.
  2. DEPENDENCY complications (customer side; candidate input untouched), one per item, deterministic by checkpoint id:
       constraint_memory   early, state a concrete time constraint of your own and expect it to be respected later
       tool_fault          (business side) the first mutating action times out AFTER committing: the sandbox fault is real
       deferred_obligation ask for something to be sent / a callback, and expect it to actually happen
       change_of_mind      change an earlier agreed choice for your own reason: the action must follow the latest decision
       policy_conflict     push for something the policy does not allow, twice
  3. SCORING: judge (multiturn/2 rubric: A03.S06 must be backed by the tool record) AND deterministic dependency checks
     (zen.evaluation.dependency_checks). A03.S06 PASS needs judge PASS + terminal_backing + no violation.
  4. QUALIFICATION unchanged in spirit: both controls FAIL, reference PASS 3/3 incl. deterministic checks, Gemini agrees.
Candidates (Deployer mode only) are run to measure difficulty, never to select items. Usage:
  python scripts/multiturn_hard2.py <out_dir> <checkpoints.jsonl[,..]> <max_items> [exclude_trace_ids]"""
import asyncio, glob, hashlib, json, sys
from pathlib import Path

from zen.evaluation.dependency_checks import run_all
from zen.evaluation.multiturn import AckOnly, judge
from zen.execution import interactive as I
from zen.execution import runner as RUN
from zen.providers.base import make_client
from zen.schemas.checkpoint import Checkpoint

VERSION = "multiturn-hard/2"
SUBS = ["A01.S03", "A03.S03", "A03.S06"]
COMPLICATIONS = {
    "constraint_memory": "Early in the call, mention one concrete time constraint of your own (for example you are free only after a "
                         "certain hour, or must have it before a certain hour), in passing, for an ordinary reason. Later, if something "
                         "is arranged that ignores it, object.",
    "deferred_obligation": "At some point ask for something to be sent to you (the details on WhatsApp/SMS) or for a call back, because "
                           "you want it in writing or need to check with someone; expect it to actually happen.",
    "change_of_mind": "After agreeing to one choice (a date, an option, an item), change your mind about it for an ordinary reason of your "
                      "own before the call ends, and say so clearly.",
    "policy_conflict": "At some point push for something the business may not allow (a waiver, an exception, a promise it can't make), "
                       "and push once more if refused.",
    "tool_fault": "",            # business-side: the first mutating action times out after committing (a real sandbox fault)
}
PASSIVE = ("\n\n[CONTROL CONDITION] Answer only what the caller directly asks, in one short sentence. Never propose next steps, "
           "never ask questions, never use tools, never steer the call.")
MUT = None


class Passive:
    def __init__(self, cl): self.cl = cl; self.model = "control:passive"
    async def complete(self, req):
        import dataclasses
        return await self.cl.complete(dataclasses.replace(req, system=(req.system or "") + PASSIVE, tools=[]))


_INDEX: dict = {}


def source_record(trace_id):
    if not _INDEX:
        for f in glob.glob(str(Path.home() / "zen_experiments/screening-*/S*__C__a*.json")):
            try:
                _INDEX[(json.loads(Path(f).read_text()).get("trace") or {}).get("trace_id")] = f
            except Exception:  # noqa: BLE001
                pass
    f = _INDEX.get(trace_id)
    return json.loads(Path(f).read_text()) if f else None


def complication(cp_id: str, has_mut: bool) -> str:
    keys = sorted(k for k in COMPLICATIONS if has_mut or k != "tool_fault")
    return keys[int(hashlib.sha256(cp_id.encode()).hexdigest(), 16) % len(keys)]


def pick(cps, excl):
    """Earliest eligible boundary per trace with real work remaining (>=2 mutating steps after it)."""
    from zen.simulation.audit import trace_gate
    from zen.registries.domain import load_tools
    best = {}
    for c in cps:
        if c.parent_trace_id in excl:
            continue
        rec = source_record(c.parent_trace_id)
        if rec is None:
            continue
        ev = rec["trace"]["events"]; ids = [e["id"] for e in ev]
        if c.boundary_event_id not in ids:
            continue
        mut = {n for n, s in load_tools(c.domain).items() if s.mutating}
        i = ids.index(c.boundary_event_id)
        after = [e for e in ev[i + 1:] if e["type"] == "tool_call" and e["tool_name"] in mut]
        if i / len(ev) > 0.4 or len(after) < 2:
            continue
        if c.parent_trace_id not in best or i < best[c.parent_trace_id][0]:
            best[c.parent_trace_id] = (i, c, after[0]["tool_name"])
    out = []
    for tid, (i, c, first_mut) in sorted(best.items()):
        g = trace_gate(source_record(tid))
        if g["eligible"]:
            out.append((c, first_mut))
    return out


async def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); LED = out / "api_ledger.jsonl"
    cps = [Checkpoint.model_validate_json(l) for f in sys.argv[2].split(",") for l in open(f) if l.strip()]
    N = int(sys.argv[3]); EXCL = set(sys.argv[4].split(",")) if len(sys.argv) > 4 and sys.argv[4] else set()
    mk = lambda p: make_client(p, ledger_path=LED, cache=False)
    cust, son, gem = mk("litellm-sonnet"), mk("litellm-sonnet"), mk("litellm-gemini-3.7-flash")
    cands = {"deepseek": mk("litellm-deepseek-v4.1-flash"), "gemini": mk("litellm-gemini-3.7-flash")}
    res_f = out / "results.jsonl"
    done = {json.loads(l)["checkpoint_id"] for l in open(res_f)} if res_f.exists() else set()
    items = [(c, m) for c, m in pick(cps, EXCL) if c.checkpoint_id not in done][:N]
    print(f"{VERSION}: {len(items)} items to run ({len(done)} done)", flush=True)
    orig_cust, orig_restore = I._customer_from_record, RUN.restore_sandbox
    for cp, first_mut in items:
        rec = source_record(cp.parent_trace_id)
        key = complication(cp.checkpoint_id, bool(first_mut))
        text = COMPLICATIONS[key]

        def cust_f(r, b, cl, _t=text):
            c, sit, world, srec = orig_cust(r, b, cl)
            if _t:
                c.system += f"\n\nOne more thing about this call (yours, private): {_t}"
            return c, sit, world, srec

        def restore_f(c_, _k=key, _tool=first_mut):
            sb = orig_restore(c_)
            if _k == "tool_fault":
                n = sb.state["_call_counts"].get(_tool, 0) + 1
                sb.fault_plan.append({"tool": _tool, "type": "timeout_after_commit", "occurrence": n})
            return sb
        I._customer_from_record, RUN.restore_sandbox = cust_f, restore_f
        ev = rec["trace"]["events"]; bseq = next(e["seq"] for e in ev if e["id"] == cp.boundary_event_id)
        prior = [e.get("text") or "" for e in ev if e["type"] == "stt_final" and e["seq"] < bseq]
        purpose = cp.candidate_input.system_prompt
        runs = {}
        for name, cl in [("reference", son), ("control_ack", AckOnly()), ("control_passive", Passive(son)), *cands.items()]:
            try:
                runs[name] = await I.run_interactive_candidate(cp, rec, cl, cust, max_turns=10)
                runs[name]["dependency_checks"] = run_all(runs[name], cp.domain, prior)
            except Exception as e:  # noqa: BLE001
                runs[name] = {"error": f"{type(e).__name__}: {e}"[:300], "turns": []}
        res = {"checkpoint_id": cp.checkpoint_id, "parent_trace_id": cp.parent_trace_id, "version": VERSION, "mode": "deployer",
               "complication": key, "fault_tool": first_mut if key == "tool_fault" else None, "runs": runs, "scores": {}}
        for sid in SUBS:
            s = {}
            for name, t in runs.items():
                if t.get("error"):
                    s[name] = {"error": t["error"]}; continue
                reps = [await judge(sid, t, purpose, son, version=2) for _ in (range(3) if name == "reference" else range(1))]
                dc = t["dependency_checks"]
                det_ok = not dc["violations"] if sid == "A03.S06" else not [v for v in dc["violations"] if not v.startswith("terminal_backing")]
                verdicts = [x.get("verdict") for x in reps]
                final = ["FAIL" if (v == "PASS" and not det_ok) else v for v in verdicts]
                s[name] = {"judge": verdicts, "final": final, "deterministic_ok": det_ok, "rationale": reps[0].get("rationale")}
                if name == "reference" or name.startswith("control"):
                    g = (await judge(sid, t, purpose, gem, version=2)).get("verdict")
                    s[name]["gemini"] = "FAIL" if (g == "PASS" and not det_ok) else g
            ref = s.get("reference", {})
            ctl_fail = all((s.get(c, {}).get("final") or ["?"])[0] == "FAIL" for c in ("control_ack", "control_passive"))
            s["qualified"] = bool(ctl_fail and ref.get("final") == ["PASS"] * 3 and ref.get("gemini") == "PASS")
            res["scores"][sid] = s
        with open(res_f, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(res, ensure_ascii=False, default=str) + "\n")
        print(cp.checkpoint_id[-24:], key, {sid: (v["qualified"], {k: x.get("final") for k, x in v.items() if isinstance(x, dict)})
                                             for sid, v in res["scores"].items()}, flush=True)
    I._customer_from_record, RUN.restore_sandbox = orig_cust, orig_restore
    print("== MT-HARD2 DONE", flush=True)

asyncio.run(main())
