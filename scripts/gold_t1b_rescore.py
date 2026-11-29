"""GOLD-T1b FINAL re-score (owner 2026-11-29). No generation; stored call records are never edited.
Writes <run>/RESCORE_FINAL.json: per call spotless/rejected, the first rejecting gate and the reasons, under the approved GOLD-T1
criteria as implemented by s2-batch/1 (S2 turn length is a batch metric, not a per-call gate) and the 005 gate fixes
(hour-words/3, tool-args-dialogue/5), re-checked in code on the stored trace.
- A call stopped by a per-turn gate stays rejected as generated (000, 001).
- A call whose only per-call findings were S2 (or a re-checked gate false positive) never reached the blocking audit at generation
  time (the audit runs only on gate-clean calls). With --audit, the SAME blocking auditor (ZEN_AUDIT_PROFILES) audits the stored
  call once; the result is stored in RESCORE_FINAL.json and the API ledger (ref audit-gate-<plan>), never in the call record.
Re-score (c) (amendment 5, --c): also re-checks the whole-call promise gate (promise/5) and re-runs the blocking audit once per call
that reaches it, with audit-context/1 (workflow + business policies; identity item only when required). Output RESCORE_C.json.
Usage: gold_t1b_rescore.py <run_dir> [--audit] [--c]"""
import asyncio, glob, json, os, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
os.environ.setdefault("ZEN_V3_GOLD", "1")
RECHECK = {"ungrounded_time", "tool_arg_unsupported"}      # validator codes re-checked in code after the 005 fixes
BATCH_ONLY = {"realism", "realism_rate"}                   # s2-batch/1


def recheck_validator(d: dict) -> list[str]:
    from zen.schemas.trace import Trace
    from zen.validation.grounding import check_time_claims
    from zen.validation.validators import ValidationReport, check_tool_args_dialogue
    t = Trace.model_validate(d["trace"]); r = ValidationReport(trace_id=t.trace_id)
    check_time_claims(t, r); check_tool_args_dialogue(t, r)
    return sorted({e.code for e in r.errors} & RECHECK)


def recheck_promise(d: dict) -> list[str]:
    from zen.engine.v2_gates import promise_issues
    return promise_issues(d["trace"])


async def main(run: Path, do_audit: bool, c: bool = False) -> None:
    out = {}
    for f in sorted(glob.glob(str(run / "calls/*.json"))):
        d = json.load(open(f)); pid = d["plan"]["plan_id"]; side = d.get("side") or {}; g = dict(d.get("gates") or {})
        rec = {"stored_gates": sorted(g), "dropped_batch_only": sorted(set(g) & BATCH_ONLY)}
        if side.get("per_turn_failed"):
            rec.update(status="rejected", first_gate="per_turn", reasons=g.get("per_turn", []), note="stopped by a per-turn gate; kept as generated")
            out[pid] = rec; continue
        for k in BATCH_ONLY: g.pop(k, None)
        if "validator" in g:
            still = recheck_validator(d); old = [x for x in g["validator"] if isinstance(x, str)]
            keep = [x for x in old if x not in RECHECK or x in still]
            rec["validator_recheck"] = {"before": old, "after": keep}
            if keep: g["validator"] = keep
            else: g.pop("validator")
        if c and "promise" in g:                     # promise/5
            still = recheck_promise(d); rec["promise_recheck"] = {"before": g["promise"], "after": still}
            if still: g["promise"] = still
            else: g.pop("promise")
        if c: g.pop("audit", None)                   # the audit is re-run below with audit-context/1
        if g:
            first = sorted(g)[0]; rec.update(status="rejected", first_gate=first, reasons=[f"{k}: {v[0] if v else ''}" for k, v in sorted(g.items())])
        elif side.get("audit_runs") and not c:
            fails = {k: v for a in side["audit_runs"] for k, v in (a.get("failures") or {}).items()}
            rec.update(status="rejected" if fails else "spotless", first_gate="audit" if fails else None,
                       reasons=[x for v in fails.values() for x in v], audit="at generation")
        elif do_audit:
            from zen.engine.audit_gate import audit as _audit, mark_tool_outcomes as _mto, screen_view as _sv, policy_context as _pc
            from zen.providers.base import make_client
            fails = {}
            for ap_ in [x for x in os.environ.get("ZEN_AUDIT_PROFILES", "engine-claude-opus").split(",") if x]:
                cl = make_client(ap_, ledger_path=run / "api_ledger.jsonl", cache=False)
                try:
                    one = await _audit(_mto(side.get("final_turns") or [], d["trace"].get("events") or []), d["plan"], d["plan"]["language"], cl,
                                       screen=_sv(d["trace"].get("agent_system_prompt") or ""),
                                       **({"policies": _pc(d["trace"].get("agent_system_prompt") or "")} if c else {}))
                except Exception as e:  # noqa: BLE001
                    one = {"_call": [f"audit error: {str(e)[:120]}"]}
                for k, v in one.items(): fails.setdefault(f"{ap_}:{k}", []).extend(v)
            rec.update(status="rejected" if fails else "spotless", first_gate="audit" if fails else None,
                       reasons=[x for v in fails.values() for x in v], audit="re-score (c): stored call, same auditor, audit-context/1" if c else "re-score (stored call, same auditor)")
        else:
            rec.update(status="audit_pending", first_gate=None, reasons=[])
        out[pid] = rec
    (run / ("RESCORE_C.json" if c else "RESCORE_FINAL.json")).write_text(json.dumps(out, ensure_ascii=False, indent=1))
    (run / ("RESCORE_AFTER_C.json" if c else "RESCORE_AFTER.json")).write_text(json.dumps({p: {"after": [] if v["status"] == "spotless" else [v.get("first_gate") or v["status"]]}
                                                        for p, v in out.items()}, indent=1))     # blind_preference --new-rescore
    print(json.dumps({p: (v["status"], v.get("first_gate")) for p, v in out.items()}))


if __name__ == "__main__":
    asyncio.run(main(Path(sys.argv[1]).expanduser(), "--audit" in sys.argv, "--c" in sys.argv))
