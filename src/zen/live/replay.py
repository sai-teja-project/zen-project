"""live-view/1 replay: convert an existing run directory (calls/*.json + api_ledger.jsonl) into live/events.jsonl.
Read-only on the run's stored files. Fields the old run never stored are written as "not recorded"."""
from __future__ import annotations

import bisect
import glob
import json
from pathlib import Path

from zen.live.events import dehome, redact

NR = "not recorded"


def _ts(x) -> float:
    if isinstance(x, (int, float)):
        return float(x)
    try:
        from datetime import datetime
        return datetime.fromisoformat(str(x).replace("Z", "+00:00")).timestamp()
    except Exception:  # noqa: BLE001
        return 0.0


def convert(run: str | Path, out_name: str = "events.jsonl") -> Path:
    run = Path(run).expanduser(); rows: list[dict] = []
    calls = [json.load(open(f, encoding="utf-8")) for f in sorted(glob.glob(str(run / "calls/*.json")))]
    rescore = {}
    for name in ("RESCORE_C.json", "RESCORE_FINAL.json"):
        if (run / name).exists():
            rescore = {"file": name, "rows": json.loads((run / name).read_text())}; break
    led = [json.loads(l) for l in (run / "api_ledger.jsonl").read_text().splitlines() if l.strip()] if (run / "api_ledger.jsonl").exists() else []
    # cost attribution: refs carrying the plan id are exact; others (agent-*, storyline) by time window between calls
    starts = []
    for d in calls:
        pid = d["plan"]["plan_id"]; t = [_ts(r.get("ts")) for r in led if str(r.get("ref") or "").startswith(pid)]
        if t: starts.append((min(t) - 120, pid))
    starts.sort(); keys = [s for s, _ in starts]

    def owner(r):
        ref = str(r.get("ref") or "")
        for d in calls:
            if d["plan"]["plan_id"] in ref: return d["plan"]["plan_id"], "exact"
        i = bisect.bisect_right(keys, _ts(r.get("ts"))) - 1
        return (starts[i][1], "by time window") if i >= 0 else (None, "unattributed")

    def E(call, type_, role, payload, turn=None, ts=0.0, profile=None):
        red: list = []
        row = {"ts": ts, "seq": len(rows) + 1, "call_id": call, "turn": turn, "role": role, "profile": profile, "type": type_,
               "payload": redact(dehome(payload), "payload", red), "replay": True}
        if red: row["redactions"] = red
        rows.append(row)

    for d in calls:
        pid = d["plan"]["plan_id"]; side = d.get("side") or {}; tr = d.get("trace") or {}; gens = (d.get("meta") or {}).get("generators") or {}
        t0 = min([_ts(r.get("ts")) for r in led if owner(r)[0] == pid] or [0.0])
        E(pid, "plan", "planner", d["plan"], ts=t0, profile=gens.get("planner"))
        E(pid, "situation", "planner", NR, ts=t0)
        E(pid, "storyline", "planner", {"storyline": side.get("storyline"), "beats": side.get("beats"), "stt_planted": side.get("stt_first")}, ts=t0)
        E(pid, "sandbox_init", "sandbox", tr.get("initial_state"), ts=t0)
        conf = {c.get("turn") for c in side.get("code_confusions") or []}
        k = -1; cust = 0
        for e in tr.get("events") or []:
            ty = e.get("type")
            if ty == "agent_generated":
                k += 1; E(pid, "agent_said", "agent", {"text": e.get("raw_text"), "ended": None}, k, t0, gens.get("agent"))
            elif ty == "customer_speech":
                cust += 1; E(pid, "caller_said", "caller", {"text": e.get("reference_text")}, cust, t0, gens.get("caller"))
            elif ty == "stt_final":
                E(pid, "stt_heard", "stt", {"text": e.get("text"), "planted": cust in conf, "stt_errors": e.get("stt_errors")}, cust, t0)
            elif ty == "tool_call":
                E(pid, "tool_call", "agent", {"id": e.get("tool_call_id"), "name": e.get("tool_name"), "arguments": e.get("arguments")}, k, t0)
            elif ty in ("tool_result", "tool_error"):
                E(pid, ty, "sandbox", {"id": e.get("tool_call_id"), "name": e.get("tool_name"), "result": e.get("result"), "error": e.get("error")}, k, t0)
                if e.get("state_delta"): E(pid, "sandbox_diff", "sandbox", {"id": e.get("tool_call_id"), "name": e.get("tool_name"), "delta": e.get("state_delta")}, k, t0)
        for a in side.get("turn_attempts") or []:
            who = "caller" if a.get("role") == "customer" else "agent"
            if "tightener" in a:
                E(pid, "tighten", "tightener", {"attempt_id": a.get("attempt_id"), "rewrite_id": a.get("rewrite_id"), "reason": a.get("reason"), "verdict": a.get("tightener"), "original": a.get("text"), "rewrite": a.get("rewrite")}, a.get("turn"), t0)
            else:
                E(pid, "gate_fail", "gate", {"who": who, "attempt_id": a.get("attempt_id"), "attempt": a.get("attempt"), "gates": a.get("gates"), "text": a.get("text")}, a.get("turn"), t0)
        E(pid, "gate_pass", "gate", NR, ts=t0)   # per-turn passes were not stored in old runs
        for a in side.get("caller_attempts") or []:
            E(pid, "retry", "gate", {"who": "caller", "attempt_id": a.get("attempt_id"), "attempt": 2, "reason": a.get("nudge"), "first": a.get("first")}, a.get("turn"), t0)
        E(pid, "gate_result", "gate", {"stored_gates": d.get("gates"), "keys": sorted(d.get("gates") or {})}, ts=t0)
        for a in side.get("audit_runs") or []:
            E(pid, "audit", "audit", {"auditor": a.get("auditor"), "failures": a.get("failures"), "when": "at generation"}, ts=t0, profile=a.get("auditor"))
        E(pid, "verdict", "gate", {"status": "rejected" if d.get("gates") else "spotless_candidate", "gates": d.get("gates"), "when": "as generated"}, ts=t0)
        if rescore and pid in rescore["rows"]:
            v = rescore["rows"][pid]
            E(pid, "verdict", "gate", {"status": v.get("status"), "first_gate": v.get("first_gate"), "reasons": v.get("reasons"), "when": rescore["file"]}, ts=t0)
        E(pid, "prompt", "engine", NR, ts=t0)
    lines = [i + 1 for i, l in enumerate((run / "api_ledger.jsonl").read_text().splitlines()) if l.strip()] if led else []
    for ln, r in zip(lines, led):
        pid, how = owner(r)
        E(pid, "request", r.get("role") or r.get("stage"), {
            "req_id": f"ledger:api_ledger.jsonl:{ln}", "ledger": str(run / "api_ledger.jsonl"), "attempt": r.get("attempt"), "request": NR,
            "response": NR, "ledger_row": r, "attribution": how,
            "usage": {k: r.get(k) for k in ("input_tokens", "output_tokens", "cached_tokens", "cache_write_tokens", "reasoning_tokens", "latency_ms", "cost_usd")},
            "cost": {"usd": r.get("cost_usd"), "source": "ledger row", "assumed": str(r.get("profile") or "").startswith("vertex") or bool(r.get("cost_unknown"))},
            **({"error": {"message": r.get("error"), "status": r.get("status"), "traceback": NR}} if r.get("error") else {})},
          ts=_ts(r.get("ts")), profile=r.get("profile"))
    o = run / "live" / out_name; o.parent.mkdir(parents=True, exist_ok=True)
    o.write_text("".join(json.dumps(x, ensure_ascii=False, default=str) + "\n" for x in rows), encoding="utf-8")
    from zen.live.complete import check
    check(run, write=True)
    return o
