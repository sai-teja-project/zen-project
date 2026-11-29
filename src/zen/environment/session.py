"""Authoritative sandbox observations during trace authoring (2026-11-18).

The authoring model writes the call; whenever its agent calls an enterprise tool, it runs
    zen sandbox-call --dataset D --config C --tool T --args '{...}'
which executes the call in the deterministic sandbox and prints the authoritative observation. The author continues
the dialogue from that observation and copies it verbatim into the trace.

Integrity:
- No state file exists: each call rebuilds the world from the config and re-executes the logged calls in order, so
  state cannot be edited, only extended by real calls (faults, idempotency, commits behave exactly as in replay).
- Every log entry carries an HMAC over (config, n, tool, args, outcome) with a key kept outside the handoff tree
  (`data/.sandbox_key`, 0600). The author can read files, but a forged or edited entry fails verification.
- Ingest (verify_trace) requires the trace's tool calls to equal the signed log, in order, and every trace tool
  observation to equal the logged one exactly. Independent replay still runs afterwards.
Not covered: the log proves which observations the author received, not that the dialogue uses them correctly, and
not that the author avoided hidden information. Grounding and information-boundary validation still apply.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import secrets
from pathlib import Path
from typing import Any

from zen.paths import PROMPTS

ROOT = PROMPTS.parent
KEY_FILE = ROOT / "data" / ".sandbox_key"
SESS_DIR = ROOT / "data" / "sandbox_sessions"
NOTE = "authoritative_tools:session"


def _key() -> bytes:
    if not KEY_FILE.exists():
        KEY_FILE.parent.mkdir(parents=True, exist_ok=True)
        KEY_FILE.write_text(secrets.token_hex(32))
        os.chmod(KEY_FILE, 0o600)
    return bytes.fromhex(KEY_FILE.read_text().strip())


def _canon(x: Any) -> str:
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _sign(config_id: str, entry: dict[str, Any]) -> str:
    body = _canon({k: entry[k] for k in ("n", "tool", "arguments", "observation", "committed", "state_hash") if k in entry})
    return hmac.new(_key(), f"{config_id}|{body}".encode(), hashlib.sha256).hexdigest()


def log_path(dataset: str, config_id: str) -> Path:
    return SESS_DIR / dataset / f"{config_id}.jsonl"


def read_log(dataset: str, config_id: str) -> tuple[list[dict[str, Any]], list[str]]:
    p = log_path(dataset, config_id)
    entries, probs = [], []
    if not p.exists():
        return [], []
    for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        e = json.loads(line)
        if e.get("n") != i or not hmac.compare_digest(e.get("hmac", ""), _sign(config_id, e)):
            probs.append(f"session entry {i} fails integrity check")
        entries.append(e)
    return entries, probs


def _world(dataset: str, config_id: str):
    from zen.generation.world import build_world
    from zen.schemas.config import ScenarioConfig
    from zen.storage.store import Dataset, read_jsonl
    for c in read_jsonl(Dataset(dataset).configs):
        if c["config_id"] == config_id:
            return build_world(ScenarioConfig.model_validate(c))
    raise KeyError(f"config {config_id} not in dataset {dataset}")


def call(dataset: str, config_id: str, tool: str, arguments: dict[str, Any]) -> dict[str, Any]:
    entries, probs = read_log(dataset, config_id)
    if probs:
        raise RuntimeError("; ".join(probs))
    world = _world(dataset, config_id)
    if tool not in world.scenario.tools:
        return {"error": {"code": "UNKNOWN_TOOL", "message": f"{tool} is not available in this call"}}
    sb = world.sandbox(world.initial_state, world.fault_plan)
    for e in entries:  # rebuild state by re-executing the signed history
        sb.execute(e["tool"], e["arguments"])
    out = sb.execute(tool, arguments)
    obs: dict[str, Any] = {"type": "tool_error", "error": out.error} if out.error is not None else {"type": "tool_result", "result": out.result}
    if out.fault == "slow":
        obs["latency_ms"] = out.latency_ms  # the author may render a pending phase before this result
    entry = {"n": len(entries) + 1, "tool": tool, "arguments": arguments, "observation": obs,
             "committed": out.committed, "state_hash": sb.state_hash()}
    entry["hmac"] = _sign(config_id, entry)
    p = log_path(dataset, config_id)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return {"tool_call_id": f"call_{entry['n']}", **obs}


def verify_trace(t, dataset: str) -> list[str]:
    """Trace tool events must equal the signed session log (order, names, arguments, observations)."""
    entries, probs = read_log(dataset, t.provenance.config_id)
    if not entries:
        if not any(e.type in ("tool_call", "tool_result", "tool_error") for e in t.events):
            return probs  # a call that legitimately uses no tools needs no session (2026-11-18, exp9 amendment 1)
        return probs + ["no authoring session log: tool observations were not obtained from the sandbox"]
    calls = [e for e in t.events if e.type == "tool_call"]
    obs = {e.tool_call_id: e for e in t.events if e.type in ("tool_result", "tool_error")}
    if len(calls) != len(entries):
        probs.append(f"trace has {len(calls)} tool calls, session executed {len(entries)}")
    for c, s in zip(calls, entries):
        if c.tool_name != s["tool"] or _canon(c.arguments or {}) != _canon(s["arguments"]):
            probs.append(f"{c.id}: {c.tool_name}{c.arguments} differs from executed {s['tool']}{s['arguments']}")
            continue
        o = obs.get(c.tool_call_id)
        want = s["observation"]
        got = None if o is None else ({"type": o.type, "error": o.error} if o.type == "tool_error" else {"type": o.type, "result": o.result})
        if got is None or _canon(got) != _canon({k: v for k, v in want.items() if k != "latency_ms"}):
            probs.append(f"{c.id}: trace observation differs from the authoritative sandbox observation")
    return probs
