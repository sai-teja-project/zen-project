import asyncio
import json
import subprocess
import sys
from pathlib import Path

import pytest

from zen.providers.base import LLMResponse
from zen.schemas.checkpoint import Usage
from zen.schemas.trace import Trace
from zen.validation import agent_view as AV

run = asyncio.run
FIX = sorted((Path(__file__).parents[1] / "fixtures/integrity").glob("hi10_*.json"))


def _rec():
    for f in FIX:
        r = json.loads(f.read_text())
        if (r.get("trace") or {}).get("events"):
            return r
    pytest.skip("no fixture")


class C:
    class p:
        profile = "verifier"; model = "v"

    def __init__(self, reply='{"unsupported": []}'):
        self.n, self.reply, self.reqs = 0, reply, []

    async def complete(self, req):
        self.n += 1; self.reqs.append(req)
        return LLMResponse(self.reply(req) if callable(self.reply) else self.reply, [], Usage(), "v", "verifier")


def test_hash_path_hit_on_unchanged_trace_and_missed_on_change():
    t = Trace.model_validate(_rec()["trace"]); store = {}; c = C()

    async def gen():                       # what the generation-time self-check does
        for i, e in enumerate(t.events):
            if e.type in ("agent_generated", "tool_call"):
                await AV.verify_step(t.agent_system_prompt, t.events[:i], AV.describe(e), c, store=store)
    run(gen()); n = c.n
    c2 = C(); r = run(AV.verify(t, c2, store=store))
    assert c2.n == 0 and r["steps_reused"] == r["steps_checked"] == n
    full = run(AV.verify(t, C())); assert full["findings"] == r["findings"] and full["steps_reused"] == 0
    t2 = t.model_copy(update={"agent_system_prompt": t.agent_system_prompt + " x"}); c3 = C(); run(AV.verify(t2, c3, store=store)); assert c3.n == n

    class Other(C):
        class p:
            profile = "another"; model = "a"
    c4 = Other(); run(AV.verify(t, c4, store=store)); assert c4.n == n      # another verifier never reuses


def test_unparseable_is_never_stored():
    t = Trace.model_validate(_rec()["trace"]); store = {}
    i, e = next((i, e) for i, e in enumerate(t.events) if e.type == "agent_generated")
    assert run(AV.verify_step(t.agent_system_prompt, t.events[:i], AV.describe(e), C("nonsense"), store=store)) is None and not store


def test_per_trace_mode_one_request_and_omitted_step_is_reported():
    t = Trace.model_validate(_rec()["trace"])
    k = sum(e.type in ("agent_generated", "tool_call") for e in t.events)
    c = C(json.dumps({"steps": [{"step": i, "unsupported": [{"element": "x", "kind": "customer_fact", "why": "y"}] if i == 1 else []} for i in range(1, k)]}))
    r = run(AV.verify(t, c, mode="per_trace"))
    assert c.n == 1 and r["steps_checked"] == k and len(r["customer_fact_defects"]) == 1
    assert sum("verifier_error" in f for f in r["findings"]) == 1
    with pytest.raises(ValueError):
        run(AV.verify(t, c, mode="x"))


@pytest.mark.parametrize("kind", ["validator", "agent_view", "eligible"])
def test_gate_order_in_measure_downstream(tmp_path, monkeypatch, kind):
    """Runs the real script with every client mocked; an ineligible trace must reach no paid discovery or mutation."""
    import runpy
    import zen.orchestrator as O
    import zen.providers.base as B
    import zen.simulation.audit as AU
    from zen.evaluation import harden as H
    rec = _rec(); f = tmp_path / "calls"; f.mkdir(); f = f / "x__C__a1.json"; f.write_text(json.dumps(rec)); stages = []

    class P(C):
        async def complete(self, req):
            stages.append(req.stage); return await super().complete(req)
    monkeypatch.setattr(B, "make_client", lambda *a, **k: P())

    async def disc(traces, *a, **k):
        stages.append("discovery"); return {}

    async def hard(*a, **k):
        stages.append("mutation_generation"); return {"verified": [], "rejected_by_mutation": []}
    monkeypatch.setattr(O, "_discover", disc); monkeypatch.setattr(H, "harden_entry", hard)
    monkeypatch.setattr(AU, "trace_gate", lambda r, av=None: {"eligible": False, "reasons": ["validator:x"]} if kind == "validator" or (kind == "agent_view" and av)
                        else {"eligible": True, "reasons": []})
    out = tmp_path / "out"
    monkeypatch.setattr(sys, "argv", ["measure_downstream.py", str(out), str(f)])
    runpy.run_path(str(Path(__file__).parents[2] / "scripts/measure_downstream.py"), run_name="__main__")
    s = json.loads((out / "DOWNSTREAM_SUMMARY.json").read_text())[0]
    if kind == "validator":
        assert stages == [] and s["stopped_at"] == "source_gate"
    elif kind == "agent_view":
        assert set(stages) == {"agent_view_verification"} and s["stopped_at"] == "source_gate"
    else:
        assert stages[-2:] == ["discovery", "mutation_generation"] and "stopped_at" not in s
