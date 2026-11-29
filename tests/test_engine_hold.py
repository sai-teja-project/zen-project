"""Whole-engine check with scripted participants (no network): a requested wait is followed by the agent, never by a no-input event, in typed mode."""
import asyncio
import json
import types

import pytest

from zen.simulation import engine as E
from zen.simulation.situation import load, situations_dir


class Fake:
    def __init__(self, fn): self.fn, self.n, self.p = fn, 0, types.SimpleNamespace(profile="fake", model="fake")
    async def complete(self, req):
        self.n += 1; return types.SimpleNamespace(text=self.fn(self.n, req), tool_calls=[], model="fake", usage=None, stop_reason="end")


def cust(n, req):
    act, say, lat = {1: ("greet", "हेलो", "hello"), 2: ("hold", "एक मिनट रुकिए", "ek minute rukiye"), 3: ("answer", "हाँ जी बोलिए", "haan ji boliye")}.get(n, ("close", "ठीक है धन्यवाद", "theek hai dhanyavaad"))
    return json.dumps({"perceived_agent_act": "x", "chosen_act": act, "disclosed_slots": [], "clean_speech": say, "spoken_latin": lat, "intention": ""}, ensure_ascii=False)


def agent(n, req): return "जी, ठीक है।" if n < 4 else "धन्यवाद।<end_call/>"


@pytest.mark.parametrize("mode,holds_timed_out", [("typed", False), ("legacy", True)])
def test_hold(monkeypatch, mode, holds_timed_out):
    for k, v in {"ZEN_CUSTOMER_MODE": "single", "ZEN_CUSTOMER_GUARD": "integrity", "ZEN_SILENCE_MODE": mode, "ZEN_TRANSCRIPT_FORMAT": "2", "ZEN_SIM_RUN_ID": "t"}.items():
        monkeypatch.setenv(k, v)
    sit = load(situations_dir() / "SYN-EB9F4C0B.yaml")
    dirc = Fake(lambda n, r: json.dumps({"fire": None, "reason": ""}))
    rec = asyncio.run(E.run_interactive(sit, "C", {"customer": Fake(cust), "agent": Fake(agent), "director": dirc}))
    ev = rec.trace["events"]
    real = [e for e in ev if e["type"] == "no_input" and (e.get("annotations") or {}).get("cause") != "line_dropout"]
    assert bool(real) is holds_timed_out
    assert any(d.get("kind") == "requested_wait" for d in rec.runtime_decisions) is (mode == "typed")
