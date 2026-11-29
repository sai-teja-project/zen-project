"""API authoring with real tool results: the generator's function-call loop executes sandbox_call in the signed session,
and ingest verification accepts a faithful author and rejects a tampering one. No network: mock provider."""
import asyncio

import pytest
import yaml

from zen.environment import session as S
from zen.generation import generator as G
from zen.generation.world import build_world
from zen.providers.base import Client
from zen.providers.mock import MockProvider
from zen.sampling.sampler import Sampler


@pytest.fixture
def world(tmp_path, monkeypatch):
    monkeypatch.setattr(S, "SESS_DIR", tmp_path / "s"); monkeypatch.setattr(S, "KEY_FILE", tmp_path / "k")
    monkeypatch.setenv("ZEN_AUTHORITATIVE_TOOLS", "unit-loop"); monkeypatch.setenv("ZEN_PROMPT_VERSION", "trace_generation/v5")
    monkeypatch.setattr(G, "PROMPT_VERSION", "trace_generation/v5")
    c = Sampler(seed=3, cfg=yaml.safe_load(open("configs/sampling/automotive_all.yaml"))).sample_one(scenario_id="AUT-ARCH-BOOKING-CANCEL", language="hi-IN")
    w = build_world(c)
    monkeypatch.setattr(S, "_world", lambda ds, cid: w)
    return c


def _run(cfg, tamper):
    cl = Client(MockProvider("mock-author", {"handler": "zen.fixtures.probe_handlers:mock_author", "tamper": tamper}))
    return asyncio.run(G.generate_one(cfg, cl))


def test_loop_executes_sandbox_and_faithful_trace_verifies(world):
    t, a = _run(world, tamper=False)
    assert a["tool_loop"] and a["tool_steps"] == 1 and t is not None
    assert "sandbox_call" in G.build_prompt(build_world(world), tool_mode="function")
    assert S.verify_trace(t, "unit-loop") == []


def test_tampered_observation_is_rejected(world):
    t, a = _run(world, tamper=True)
    assert any("differs from the authoritative" in p for p in S.verify_trace(t, "unit-loop"))


def test_retry_is_a_new_request_not_a_cache_hit(world):
    from zen.providers.base import LLMRequest
    from zen.schemas.checkpoint import Message
    k = lambda salt, seed: LLMRequest(system="s", messages=[Message(role="user", content="p")], seed=seed,
                                      metadata={"cache_salt": salt}).cache_key("x")
    assert k(world.config_id, world.seed) != k(f"{world.config_id}:attempt2", world.seed + 1)
