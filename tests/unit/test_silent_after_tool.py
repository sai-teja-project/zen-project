"""A tool call accompanied only by the private <pace> line must not hand the floor back (hi10 and the C+ batch: 6 turns each)."""
import asyncio

from zen.providers.base import LLMResponse
from zen.schemas.checkpoint import Usage
from zen.simulation import engine as E
from zen.simulation.situation import load, situations_dir


class C:
    class p:
        profile = model = "fake"

    def __init__(self):
        self.agent = 0

    async def complete(self, req):
        t, tc = "{}", []
        if req.stage == "agent_turn":
            self.agent += 1
            if self.agent == 1:
                t, tc = "<pace>now: check; later: none; settled: none</pace>", [{"id": "x", "name": req.tools[0]["name"], "arguments": {}}]
            else:
                t = "<pace>now: answer; later: none</pace> जी, बताइए।"
        elif req.stage == "customer_turn":
            t = '{"state_update": {}, "mode": "reply", "utterance": "हाँ जी"}'
        return LLMResponse(t, tc, Usage(), "fake", "fake")


def test_agent_speaks_after_the_tool_result(monkeypatch):
    monkeypatch.setattr(E, "V2PLUS", True); monkeypatch.setattr(E, "REALIZE_V", "4"); monkeypatch.setattr(E, "MAX_TURNS", 1)
    c = C()
    rec = asyncio.run(E.run_interactive(load(situations_dir() / "SYN-DC13210D.yaml"), "C", {k: c for k in ("customer", "agent", "director")}))
    ty = [e["type"] for e in rec.trace["events"] if e["type"] != "call_ended"]
    i = next(k for k, t in enumerate(ty) if t in ("tool_result", "tool_error"))
    assert next(t for t in ty[i + 1:] if t in ("agent_generated", "customer_speech")) == "agent_generated"
