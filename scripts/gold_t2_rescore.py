"""GOLD-T2 re-score under amendment 8 (owner 2026-11-30). In code only: no model calls, no new audits, stored call records unchanged.
Writes <run>/RESCORE_A8.json with, per call, (a) the verdict as generated and (b) the verdict after amendment 8, with sources.

(b) rules:
- End-of-call: the validator codes amendment 8 changes (tool_arg_unsupported, customer_heard_undelivered, stt_number_words) are re-run
  on the stored trace with the amended validators; heard-only/2 gets the caller view recorded in the live recording
  (caller_view_build). The result_fidelity gate is re-run (fidelity/2). Every other stored gate reason stands.
- Per-turn stop: each failed attempt of the stopping turn is re-evaluated with the amended per-turn gates on exactly the events the
  gate saw (stored trace up to the recorded trace_events_upto, the attempt's own tool events, the attempt text). Only the gates that
  failed are re-run; the others passed as recorded and their code is unchanged. If the stop clears, the call is still INCOMPLETE:
  everything after the stop was never generated, so it cannot be scored without regeneration.
- A call that becomes gate-clean but never reached the blocking audit stays unaudited (no new audits): 'gate-clean, not audited'.
- Spotless requires gate-clean AND a passing audit at generation.
Usage: gold_t2_rescore.py <run_dir>"""
import json, os, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
os.environ.setdefault("ZEN_V2", "1"); os.environ.setdefault("ZEN_V3_GOLD", "1")
A8_CODES = {"tool_arg_unsupported", "customer_heard_undelivered", "stt_number_words"}
SOURCE = {"tool_arg_unsupported": "agent (tool argument not said before the call)", "customer_heard_undelivered": "caller",
          "stt_number_words": "STT channel", "audit": "agent (audit-reported)", "per_turn": "agent (per-turn gate)",
          "completeness": "consequence of the per-turn stop"}


def recorded(run: Path) -> tuple[dict, dict]:
    views, upto = {}, {}
    for ln in open(run / "live/events.jsonl"):
        e = json.loads(ln); p = e.get("payload") or {}
        if e.get("type") == "decision" and isinstance(p, dict) and p.get("what") == "caller_view_build":
            views[e["call_id"]] = json.dumps(p["view"], ensure_ascii=False, default=str)           # the latest attempt wins
        if e.get("type") == "gate_eval" and isinstance(p, dict) and p.get("who") == "agent" and p.get("verdict") == "fail":
            upto[f"{e['call_id']}-a{e['turn']}" + (f"-R{p['attempt']}" if p["attempt"] > 1 else "")] = p["inputs"]["trace_events_upto"]
    return views, upto


def _num(i): return int(i[1:])


def attempt_events(d: dict, a: dict, upto: int) -> list[dict]:
    tids = {x["id"] for x in a["tool_events"]}
    pre = [e for e in d["trace"]["events"] if _num(e["id"]) <= upto and e["id"] not in tids] + [x for x in a["tool_events"] if _num(x["id"]) <= upto]
    return sorted(pre, key=lambda e: _num(e["id"])) + [{"id": f"E{upto + 1}", "type": "agent_generated", "raw_text": a["text"]}]


def regate_attempt(gates: dict, ev: list[dict]) -> dict:
    from zen.engine import tool_integrity as T
    from zen.engine import v3_turn_gates as PT
    out = {}
    for g in gates:
        if g == "promise": r = PT.promise_turn_issues(ev)
        elif g == "result_fidelity": r = T.fidelity_issues(ev) + T.field_issues(ev) + T.unavailability_issues(ev) + T.outcome_issues(ev)
        elif g == "early_close": r = PT.close_blocked(True, {"kind": "pending"}, False, set(), handoff=PT.handoff_done(ev))
        else: r = gates[g]                                     # a gate amendment 8 does not change: stands as recorded
        if r: out[g] = r
    return out


def recheck_validators(d: dict, view: str) -> list[str]:
    from zen.schemas.trace import Trace
    from zen.validation.validators import ValidationReport, check_information_boundaries, check_stt_script, check_tool_args_dialogue
    t = Trace.model_validate(d["trace"]); r = ValidationReport(trace_id=t.trace_id)
    check_tool_args_dialogue(t, r); check_stt_script(t, r)
    check_information_boundaries(t, {e.id: e for e in t.events}, r, caller_view=view)
    return [f"{e.code} {getattr(e, 'event_id', '')}: {e.message[:140]}" for e in r.errors if e.code in A8_CODES]


def main(run: Path) -> dict:
    from zen.engine import tool_integrity as T
    views, upto = recorded(run); out = {}
    plans = [p["plan_id"] for p in json.loads((run / "plans.json").read_text())]
    for pid in plans:
        f = run / "calls" / f"{pid}.json"
        if not f.exists():
            out[pid] = {"a": {"status": "engine failure", "source": "engine (proxy HTTP 401; never completed)"},
                        "b": {"status": "engine failure", "source": "engine (amendment 8 does not apply)"}}; continue
        d = json.loads(f.read_text()); side = d.get("side") or {}; g = dict(d.get("gates") or {})
        fails = {k: v for a in side.get("audit_runs") or [] for k, v in (a.get("failures") or {}).items()}
        audited = bool(side.get("audit_runs"))
        # (a) as generated
        if not g and audited and not fails: a_ = {"status": "spotless"}
        else:
            first = ("per_turn" if "per_turn" in g else sorted(g)[0]) if g else "audit"
            a_ = {"status": "rejected", "first_gate": first, "gates": sorted(g) if g else ["audit"]}
        # (b) amendment 8
        b = dict(g); notes = []; pt = side.get("per_turn_failed")
        for x in side.get("turn_attempts") or []:
            if x.get("role") != "agent" or not x.get("gates") or x["attempt_id"] not in upto: continue
            now = regate_attempt(x["gates"], attempt_events(d, x, upto[x["attempt_id"]]))
            x["_a8"] = now
            if not now and not (pt and x["turn"] == pt.get("turn")):
                notes.append(f"{x['attempt_id']} ({', '.join(sorted(x['gates']))}) would pass under amendment 8; the stored call keeps the accepted retry")
        if pt:
            stop = [x for x in side["turn_attempts"] if x.get("turn") == pt.get("turn") and x.get("gates") and x["attempt_id"] in upto]
            first_pass = next((x["attempt_id"] for x in stop if not x["_a8"]), None)
            if first_pass:
                b.pop("per_turn", None); b.pop("completeness", None)
                b["incomplete"] = [f"per-turn stop at agent turn {pt['turn']} clears under amendment 8 ({first_pass} passes), but the call was "
                                   "stopped there: the rest was never generated, so it cannot be scored without regeneration"]
        if "validator" in b or "heard_only" in b or "stt_channel" in b:
            still = recheck_validators(d, views.get(pid, ""))
            for k in ("validator", "heard_only", "stt_channel"):
                if k in b:
                    keep = [c for c in b[k] if c not in A8_CODES or any(s.startswith(c) for s in still)]
                    if keep: b[k] = keep
                    else: b.pop(k)
            if still: b["_evidence"] = still
        if "result_fidelity" in b:
            ev = d["trace"].get("events") or []
            r = T.fidelity_issues(ev) + T.field_issues(ev) + T.unavailability_issues(ev) + T.outcome_issues(ev)
            if r: b["result_fidelity"] = r
            else: b.pop("result_fidelity")
        ev_ = b.pop("_evidence", None)
        if "audit" in b: b.pop("audit")
        if b:
            first = sorted(b)[0]
            src = "gate false positive stopped the call (cleared); needs regeneration" if first == "incomplete" else SOURCE.get((b.get("validator") or [first])[0], first)
            b_ = {"status": "incomplete" if first == "incomplete" else "rejected", "first_gate": first, "gates": {k: v for k, v in b.items()}, "source": src}
        elif audited:
            b_ = {"status": "rejected" if fails else "spotless", **({"first_gate": "audit", "source": "agent (audit-reported)",
                                                                       "audit": [x for v in fails.values() for x in v]} if fails else {})}
        else:
            b_ = {"status": "gate-clean, not audited", "source": "unknown until audited (no new audits under this milestone)"}
        if ev_: b_["evidence"] = ev_
        if notes: b_["per_turn_notes"] = notes
        out[pid] = {"a": a_, "b": b_}
    cnt = lambda k: {s: sum(1 for v in out.values() if v[k]["status"] == s) for s in sorted({v[k]["status"] for v in out.values()})}
    res = {"version": "gold-t2-rescore/a8", "amendment": "docs/amendments/2026-11-30-amendment-8-gate-fixes.md", "model_calls": 0,
           "new_audits": 0, "stored_records_changed": 0, "counts": {"a_as_generated": cnt("a"), "b_after_amendment_8": cnt("b")}, "calls": out}
    (run / "RESCORE_A8.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    return res


if __name__ == "__main__":
    r = main(Path(sys.argv[1]).expanduser())
    print(json.dumps(r["counts"]))
    for p, v in r["calls"].items():
        print(p, "| a:", v["a"]["status"], v["a"].get("first_gate") or "", "| b:", v["b"]["status"], v["b"].get("first_gate") or "", "|", v["b"].get("source", ""))
