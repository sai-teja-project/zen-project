"""live-view/1 completeness check. A run with the stream on FAILS if any check fails; the viewer shows a red banner.
1 ledger <-> request: every api_ledger row written while the stream was on maps to exactly one `request` event, and vice versa.
2 stored attempts and gate results: every turn attempt, caller retry and stored gate result in calls/*.json has its event.
3 model calls reach the writer: per call, the successful caller/agent/tightener request events equal the call's stored request count;
  audit request events equal the stored audit runs.
4 every system-prompt hash a request refers to has its full text in the stream.
5 recorded live (a replay of an old run fails this one: prompts, gate passes and other fields were never stored).
6 every stored caller turn (customer_speech with text, a barge-in included) has a caller_said event (owner fix 7: GOLD-T5 002)."""
from __future__ import annotations

import glob
import json
from pathlib import Path

from zen.live.events import emit, read

CALL_STAGES = {"v3_caller", "v3_agent", "v3_tighten"}


def _stage(e: dict):
    p = e.get("payload") or {}; r = p.get("request")
    return r.get("stage") if isinstance(r, dict) else (p.get("ledger_row") or {}).get("stage")


def _rows(p: Path) -> list[dict]:
    if not p.exists():
        return []
    out = []
    for i, l in enumerate(p.read_text(encoding="utf-8").splitlines()):
        if l.strip():
            try: r = json.loads(l); r["_line"] = i + 1; out.append(r)
            except json.JSONDecodeError: out.append({"_line": i + 1, "_bad": True})  # noqa: E701
    return out


def check(run: str | Path, write: bool = False) -> dict:
    run = Path(run).expanduser(); ev = [e for e in read(run) if e.get("type") != "completeness"]
    checks = []

    def C(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
    req = [e for e in ev if e.get("type") == "request"]
    replay = any(e.get("replay") for e in ev)
    # 1 ledger <-> request
    t0 = min((e["ts"] for e in ev if e.get("ts")), default=0)
    ledgers = {str(run / "api_ledger.jsonl")} | {str(Path((e["payload"] or {})["ledger"]).expanduser()) for e in req if (e["payload"] or {}).get("ledger")}
    by_id: dict = {}
    for e in req:
        rid = (e["payload"] or {}).get("req_id"); by_id.setdefault(rid, []).append(e)
    dup_events = [k for k, v in by_id.items() if len(v) > 1]
    unmatched_rows, rows_seen = [], set()
    for L in sorted(x for x in ledgers if x):
        for r in _rows(Path(L).expanduser()):              # event paths are written relative to ~ (dehome)
            if r.get("_bad"): unmatched_rows.append({"ledger": L, "line": r["_line"], "why": "unparseable row"}); continue  # noqa: E701
            if not replay and float(r.get("ts") or 0) < t0 - 1: continue          # written before this stream started  # noqa: E701
            rid = r.get("live_req_id") if not replay else f"ledger:{Path(L).name}:{r['_line']}"
            if rid is None or rid not in by_id: unmatched_rows.append({"ledger": L, "line": r["_line"], "ref": r.get("ref"), "why": "no request event"})
            else: rows_seen.add(rid)
    orphan_events = [k for k, v in by_id.items() if (v[0]["payload"] or {}).get("ledger") and k not in rows_seen]
    C("ledger_rows_map_to_request_events", not unmatched_rows and not dup_events and not orphan_events,
      {"ledger_rows_unmatched": unmatched_rows[:50], "n_unmatched": len(unmatched_rows), "duplicate_request_ids": dup_events[:50],
       "request_events_without_row": orphan_events[:50], "request_events": len(req),
       "request_events_without_ledger": sum(1 for e in req if not (e["payload"] or {}).get("ledger"))})
    # 6 every stored caller turn reaches the stream (owner fix 7, GOLD-T5 002: the barge-in caller turn had no event)
    missing_caller = []
    for f in sorted(glob.glob(str(run / "calls/*.json"))):
        d = json.load(open(f, encoding="utf-8")); pid = d["plan"]["plan_id"]
        stored = [e for e in ((d.get("trace") or {}).get("events") or []) if e.get("type") == "customer_speech" and (e.get("reference_text") or "").strip()]
        live = [e for e in ev if e.get("type") == "caller_said" and e.get("call_id") == pid]
        if pid in {x.get("call_id") for x in ev if x.get("type") == "plan"} and len(live) < len(stored):
            missing_caller.append({"call": pid, "stored_caller_turns": len(stored), "caller_said_events": len(live),
                                   "barge_in_turns": sum(1 for e in stored if e.get("overlaps_with"))})
    C("caller_turns_reach_stream", not missing_caller, {"calls": missing_caller})
    # 2 + 3 per stored call
    calls_in_stream = {e.get("call_id") for e in ev if e.get("type") == "plan"}
    att_ids = {(e["payload"] or {}).get("attempt_id") for e in ev if e.get("type") in ("gate_fail", "tighten", "retry") and isinstance(e.get("payload"), dict)}
    miss_att, miss_gate, req_mismatch, audit_mismatch = [], [], [], []
    for f in sorted(glob.glob(str(run / "calls/*.json"))):
        d = json.load(open(f, encoding="utf-8")); pid = d["plan"]["plan_id"]
        if pid not in calls_in_stream:
            miss_att.append({"call": pid, "why": "stored call has no events at all"}); continue
        side = d.get("side") or {}
        for a in (side.get("turn_attempts") or []) + (side.get("caller_attempts") or []):
            if a.get("attempt_id") not in att_ids: miss_att.append({"call": pid, "attempt_id": a.get("attempt_id")})
        gr = [e for e in ev if e.get("type") == "gate_result" and e.get("call_id") == pid]
        if not gr or sorted((gr[-1]["payload"] or {}).get("keys") or []) != sorted(d.get("gates") or {}):
            miss_gate.append({"call": pid, "stored": sorted(d.get("gates") or {}), "event": (gr[-1]["payload"] or {}).get("keys") if gr else None})
        t_last = max([e.get("ts") or 0 for e in ev if e.get("type") == "plan" and e.get("call_id") == pid] or [0])   # final attempt only
        n_ok = sum(1 for e in req if e.get("call_id") == pid and not (e["payload"] or {}).get("error")
                   and _stage(e) in CALL_STAGES and (e.get("ts") or 0) >= t_last)
        want = (d.get("meta") or {}).get("requests")
        if replay or want != n_ok: req_mismatch.append({"call": pid, "stored_requests": want, "request_events": n_ok})
        mock_audit = (side.get("audit_runs") or [{}])[0].get("auditor") == "mock" if side.get("audit_runs") else False
        n_aud = sum(1 for e in req if e.get("call_id") == pid and "audit" in str(_stage(e)) and not (e["payload"] or {}).get("error"))
        if side.get("audit_runs") and not mock_audit and n_aud < len(side["audit_runs"]):
            audit_mismatch.append({"call": pid, "audit_runs": len(side["audit_runs"]), "audit_request_events": n_aud})
    C("stored_attempts_have_events", not miss_att, {"missing": miss_att[:100], "n_missing": len(miss_att)})
    C("stored_gate_results_have_events", not miss_gate, {"mismatch": miss_gate})
    C("model_calls_reach_event_writer", not req_mismatch and not audit_mismatch, {"calls": req_mismatch, "audits": audit_mismatch})
    shas = {(e["payload"] or {})["request"].get("system_sha") for e in req if isinstance((e["payload"] or {}).get("request"), dict)}
    full = {(e["payload"] or {})["request"]["system_sha"] for e in req if isinstance((e["payload"] or {}).get("request"), dict) and (e["payload"]["request"].get("system") is not None)}
    C("system_prompts_resolvable", not (shas - full) and not replay, {"unresolved": sorted(x for x in shas - full if x)[:50]} if not replay else "replay: prompts not recorded")
    C("recorded_live", not replay, "replay of a run recorded before live-view/1: prompts, per-turn gate passes, situations, governor decisions and code decisions were not stored" if replay else "live")
    rep = {"version": "live-completeness/1", "ok": all(c["ok"] for c in checks), "checks": checks, "events": len(ev)}
    if write:
        (run / "live").mkdir(parents=True, exist_ok=True)
        (run / "live" / "COMPLETENESS.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1))
        import os
        prev = os.environ.get("ZEN_LIVE_DIR"); os.environ["ZEN_LIVE_DIR"] = str(run)
        try: emit("completeness", "engine", rep)
        finally:
            if prev is None: os.environ.pop("ZEN_LIVE_DIR", None)
            else: os.environ["ZEN_LIVE_DIR"] = prev
    return rep
