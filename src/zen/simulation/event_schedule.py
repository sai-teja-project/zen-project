"""event-schedule/1: per-call events sampled before the call and injected by the orchestrator (ZEN_EVENT_SCHEDULE=1). An event stays pending until an
eligible point is reached, so it is deferred rather than lost; planned vs witnessed is recorded. Nothing the agent says is scripted."""
from __future__ import annotations

import contextvars
import os
import random
from pathlib import Path
from typing import Any

import yaml

VERSION = "event-schedule/1"
CFG = Path(__file__).resolve().parents[3] / "configs/simulation/event_rates.yaml"
EARLY: contextvars.ContextVar[bool] = contextvars.ContextVar("event_early", default=False)      # retry: place at the first eligible point


def on() -> bool:
    return os.environ.get("ZEN_EVENT_SCHEDULE", "0") == "1"


def cfg() -> dict:
    c = yaml.safe_load(CFG.read_text())
    if os.environ.get("ZEN_EVENT_STRESS", "0") == "1":          # mechanism test only; never for a released batch
        for v in c["events"].values():
            v["rate"] = 1.0
    return c


def turn_target(key: str) -> int:
    rng = random.Random(f"{VERSION}|turns|{key}"); b = cfg()["turn_target"]; x = rng.choices(b, [z[2] for z in b])[0]
    return rng.randint(x[0], x[1])


class Schedule:
    def __init__(self, sit, sd_tools: list[str]):
        from zen.simulation.situation import expected_fault_tools
        c = cfg(); rng = random.Random(f"{VERSION}|{sit.id}|{sit.seed}"); self.witnessed: dict[str, Any] = {}; self.planned: dict[str, dict] = {}
        ok = sorted(expected_fault_tools(sit.archetype, sit.domain) & set(sd_tools)); self.late_ms = c["late_ms"]
        used = {e.effect.get("tool") for e in sit.world_events if e.effect.get("kind") == "sandbox_fault"}
        for k, v in c["events"].items():
            hit, r = rng.random() < v["rate"], rng.random()
            if not hit:
                continue
            if k.startswith("tool_"):
                free = [t for t in ok if t not in used]
                if not free:
                    continue                                    # no free on-flow tool in this package: not planned
                t = free[int(r * len(free))]; used.add(t); self.planned[k] = {"tool": t}
            else:
                self.planned[k] = {"from_turn": 1 if EARLY.get() else 1 + int(r * 3)}

    def pending(self, k: str, turn: int) -> bool:
        p = self.planned.get(k)
        return bool(p) and k not in self.witnessed and turn >= p.get("from_turn", 0)

    def arm(self, rt, sb) -> None:
        for k, typ in (("tool_result_late", "slow"), ("tool_timeout", "timeout_before_commit")):
            if k in self.planned:
                eff = {"kind": "sandbox_fault", "tool": self.planned[k]["tool"], "type": typ, **({"latency_ms": self.late_ms} if typ == "slow" else {})}
                sb.world_event(f"SCHED-{k}", eff); rt._add("business_state_update", ["evaluator"], annotations={"world_event": f"SCHED-{k}", "effect": eff})

    def finish(self, events) -> dict:
        ev = list(events)
        for k in ("tool_result_late", "tool_timeout"):
            if k in self.planned:
                t = self.planned[k]["tool"]
                for i, e in enumerate(ev):
                    if e.tool_name != t or not i: continue
                    if k == "tool_timeout" and e.type == "tool_error" and (e.error or {}).get("code") == "TIMEOUT": self.witnessed[k] = e.id
                    if k == "tool_result_late" and e.type == "tool_result" and e.timestamp_ms - next(x.timestamp_ms for x in reversed(ev[:i]) if x.tool_call_id == e.tool_call_id) >= self.late_ms: self.witnessed[k] = e.id
        if "no_input" in self.planned and "no_input" not in self.witnessed:
            pass
        return {"version": VERSION, "early": EARLY.get(), "planned": self.planned, "witnessed": self.witnessed, "missing": sorted(set(self.planned) - set(self.witnessed))}
