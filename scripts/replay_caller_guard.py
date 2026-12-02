"""Replay caller-drift-guard/2 on a stored run's live events (₹0, counts only; no text printed). Usage: replay_caller_guard.py <run_dir>"""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
from zen.engine.caller_guard import VERSION, must_answer_first  # noqa: E402


def replay(run: Path) -> dict:
    ev = [json.loads(l) for l in (run / "live/events.jsonl").read_text().splitlines() if l.strip()]
    retried = {(e["call_id"], e.get("turn")): e["payload"] for e in ev
               if e.get("type") == "retry" and (e.get("payload") or {}).get("who") == "caller" and e["payload"].get("first") is not None}
    last: dict = {}; out = {"version": VERSION, "caller_turns": 0, "v1_fired": 0, "v2_would_fire": 0, "both": 0, "v2_only": 0}
    for e in ev:
        t, c, p = e.get("type"), e.get("call_id"), e.get("payload") or {}
        if t == "agent_said": last[c] = p.get("text") or ""
        if t != "caller_said": continue
        out["caller_turns"] += 1; r = retried.get((c, e.get("turn")))
        first = r["first"] if r else (p.get("text") or "")
        was = bool(r and str(r.get("reason", "")).startswith("Answer the agent")); now = must_answer_first(last.get(c), first)
        out["v1_fired"] += was; out["v2_would_fire"] += now; out["both"] += was and now; out["v2_only"] += now and not was
    return out


if __name__ == "__main__":
    print(json.dumps(replay(Path(sys.argv[1]).expanduser())))
