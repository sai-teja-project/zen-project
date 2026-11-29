"""Signed execution receipts for simulated calls (2026-11-19), in the existing session-log format
(zen.environment.session): {n, tool, arguments, observation, committed, state_hash, hmac} plus state_hash_before and
state_delta. Director record changes are receipts too (tool "__world_event__"). After the call, `verify` rebuilds the
state from the initial world by re-executing the signed history and checks every signature and the final state."""
from __future__ import annotations

import copy
from typing import Any

from zen.environment.session import _sign
from zen.simulation.situation import _set


class ReceiptSandbox:
    def __init__(self, sb, config_id: str):
        self.sb, self.config_id, self.receipts = sb, config_id, []

    def __getattr__(self, k):                       # state, fault_plan, log, public_state ... pass through
        return getattr(self.sb, k)

    def _append(self, entry: dict[str, Any]) -> None:
        entry["n"] = len(self.receipts) + 1
        entry["hmac"] = _sign(self.config_id, entry)
        self.receipts.append(entry)

    def execute(self, tool: str, arguments: dict[str, Any]):
        before = self.sb.state_hash()
        out = self.sb.execute(tool, arguments)
        obs = {"type": "tool_error", "error": out.error} if out.error is not None else {"type": "tool_result", "result": out.result}
        self._append({"tool": tool, "arguments": arguments, "observation": obs, "committed": out.committed,
                      "state_hash_before": before, "state_hash": self.sb.state_hash(), "state_delta": out.state_delta or {},
                      "fault": out.fault, "fault_plan_len": len(self.sb.fault_plan)})
        return out

    def world_event(self, event_id: str, effect: dict[str, Any]) -> None:
        before = self.sb.state_hash()
        if effect.get("kind") == "record_change":
            _set(self.sb.state, effect["path"], effect["value"])
        elif effect.get("kind") == "sandbox_fault":
            n = self.sb.state["_call_counts"].get(effect["tool"], 0) + 1
            self.sb.fault_plan.append({"tool": effect["tool"], "type": effect["type"], "occurrence": n, **({"latency_ms": effect["latency_ms"]} if effect.get("latency_ms") else {})})
        self._append({"tool": "__world_event__", "arguments": {"event": event_id, "effect": effect}, "observation": {"type": "world_event"},
                      "committed": effect.get("kind") == "record_change", "state_hash_before": before, "state_hash": self.sb.state_hash(),
                      "fault_plan_len": len(self.sb.fault_plan)})


def verify(world, config_id: str, receipts: list[dict[str, Any]], final_hash: str) -> dict[str, Any]:
    import hmac
    problems = []
    sb = world.sandbox()
    for i, e in enumerate(receipts, 1):
        body = {k: v for k, v in e.items() if k != "hmac"}
        if e.get("n") != i or not hmac.compare_digest(e.get("hmac", ""), _sign(config_id, body)):
            problems.append(f"receipt {i}: bad sequence or signature")
        if e["tool"] == "__world_event__":
            eff = e["arguments"]["effect"]
            if eff.get("kind") == "record_change":
                _set(sb.state, eff["path"], copy.deepcopy(eff["value"]))
            elif eff.get("kind") == "sandbox_fault":
                n = sb.state["_call_counts"].get(eff["tool"], 0) + 1
                sb.fault_plan.append({"tool": eff["tool"], "type": eff["type"], "occurrence": n})
        else:
            out = sb.execute(e["tool"], e["arguments"])
            obs = {"type": "tool_error", "error": out.error} if out.error is not None else {"type": "tool_result", "result": out.result}
            if obs != e["observation"]:
                problems.append(f"receipt {i}: replayed observation differs")
        if sb.state_hash() != e["state_hash"]:
            problems.append(f"receipt {i}: replayed state hash differs")
    if sb.state_hash() != final_hash:
        problems.append("final state differs from replay")
    return {"replay_verified": not problems, "receipts": len(receipts), "problems": problems}
