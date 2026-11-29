"""register-guidance/1 wiring in Method C, the independent simulation (offline). Proves the agent block reaches ONLY the
reference-agent generation request (never the trace or deployer prompt that candidates see); the customer block reaches
ONLY the customer simulator; neither crosses an information boundary; and the switch off leaves prompts unchanged."""
import asyncio
from types import SimpleNamespace

import pytest

from zen.simulation import register as R
from zen.simulation.situation import build, load, situations_dir

SIT = situations_dir() / "SYN-C44E4AA2.yaml"


class Capture:
    p = SimpleNamespace(profile="mock-agent")

    def __init__(self):
        self.reqs = []

    async def complete(self, req):
        self.reqs.append(req)
        return SimpleNamespace(text="जी, बताइए। <end_call/>", tool_calls=[], model="mock", usage=None, raw={})


def _actors(monkeypatch, on: bool):
    monkeypatch.setenv("ZEN_REGISTER_GUIDANCE", "1" if on else "0")
    from zen.simulation import engine as E
    from zen.simulation.runtime import IdentityRealiser, Runtime
    sit = load(SIT); world = build(sit)
    rec = E.SimulationRecord(E.SIM_VERSION, "C", sit.id, "x")
    rt = Runtime(sit.language, dict(sit.channel), sit.seed, IdentityRealiser(), stochastic=False); rt.start()
    cl = Capture()
    agent = E.Agent(sit, world, world.sandbox(), rt, cl, rec, [])
    cust = E.Customer(sit, Capture(), rec, [])
    return sit, world, rec, agent, cust, cl


def test_agent_block_generation_only(monkeypatch):
    sit, world, rec, agent, cust, cl = _actors(monkeypatch, True)
    asyncio.run(agent.act(0))
    sent = cl.reqs[0].system
    assert R.agent_block().strip() in sent                       # reaches the reference-agent request
    assert "HOW GOOD HUMAN AGENTS" not in world.agent_system_prompt   # never the deployer/candidate prompt (trace prompt)
    assert "HOW REAL CALLERS" not in sent                         # customer guidance never reaches the agent
    assert any("agent block (generation-only)" in n for n in rec.notes)


def test_customer_block_customer_only(monkeypatch):
    sit, world, rec, agent, cust, cl = _actors(monkeypatch, True)
    assert R.customer_block().strip() in cust.system
    assert "HOW GOOD HUMAN AGENTS" not in cust.system             # agent guidance never reaches the customer
    for leak in ("Tools available", "check_rsa_coverage", world.agent_system_prompt[:120]):
        assert leak not in cust.system                            # no deployer instructions or tools in the customer prompt


def test_switch_off_leaves_prompts_unchanged(monkeypatch):
    _, w_on, _, a_on, c_on, _ = _actors(monkeypatch, True)
    _, w_off, _, a_off, c_off, _ = _actors(monkeypatch, False)
    assert a_off.system + R.agent_block() == a_on.system
    assert c_off.system + R.customer_block() == c_on.system
    assert w_on.agent_system_prompt == w_off.agent_system_prompt  # the candidate-facing prompt is identical either way


def test_blocks_are_calibrated_from_registries_not_held_out_reference():
    rec = R.record()
    assert "realism_reference_automotive_v1" in rec["held_out"]
    assert "28%" in R.agent_block() and "6 words" in R.customer_block()
