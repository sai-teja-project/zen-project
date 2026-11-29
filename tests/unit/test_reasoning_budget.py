import asyncio

import pytest

from zen.providers import adapters as A
from zen.providers.base import LLMRequest, ProviderConfigError, load_profiles
from zen.schemas.checkpoint import Message

P = load_profiles()


def body(monkeypatch, cls, cfg, stage):
    seen = {}

    async def post(url, headers, b, timeout):
        seen.update(b)
        return {"content": [{"type": "text", "text": "x"}], "choices": [{"message": {"content": "x"}}], "candidates": [{"content": {"parts": [{"text": "x"}]}}]}
    monkeypatch.setattr(A, "_post", post)
    asyncio.run(cls("p", {"model": "m", "base_url": "http://x", **cfg})._call(LLMRequest("s", [Message(role="user", content="u")], stage=stage)))
    return seen


def rb(name):
    return {k: P[name][k] for k in ("reasoning_budget", "reasoning_off") if k in P[name]}


def test_default_bodies_unchanged(monkeypatch):
    monkeypatch.delenv("ZEN_REASONING_BUDGET", raising=False)
    for cls, n in ((A.AnthropicProvider, "litellm-sonnet"), (A.OpenAICompatProvider, "litellm-gemini-3.7-flash")):
        for st in ("judge", "mutation_generation", "agent_turn"):
            assert body(monkeypatch, cls, rb(n), st) == body(monkeypatch, cls, {}, st)


def test_configured_budgets_on_the_wire(monkeypatch):
    monkeypatch.setenv("ZEN_REASONING_BUDGET", "1")
    g = rb("litellm-gemini-3.7-flash")
    for st in ("judge", "agent_view_verification", "discovery_completion", "assertion_repair"):
        assert body(monkeypatch, A.OpenAICompatProvider, g, st)["reasoning_effort"] == "none"
    assert body(monkeypatch, A.OpenAICompatProvider, g, "discovery")["reasoning_effort"] == "low"
    s = rb("litellm-sonnet")
    assert body(monkeypatch, A.AnthropicProvider, s, "mutation_generation")["output_config"] == {"effort": "low"}
    for st in ("agent_turn", "customer_turn", "customer_single", "situation_synthesis"):
        b = body(monkeypatch, A.AnthropicProvider, s, st)
        assert "thinking" not in b and "output_config" not in b
    for st in ("whole_call_author", "turn_repair"):            # 2026-11-26 (cost): effort low -- the only setting that reduced thinking in the probe
        assert body(monkeypatch, A.AnthropicProvider, s, st)["output_config"] == {"effort": "low"}
    assert body(monkeypatch, A.GeminiProvider, g, "judge")["generationConfig"]["thinkingConfig"] == {"thinkingLevel": "minimal"}
    assert body(monkeypatch, A.GeminiProvider, g, "discovery")["generationConfig"]["thinkingConfig"] == {"thinkingLevel": "low"}


def test_off_on_anthropic_must_be_explicit_and_bad_level_fails(monkeypatch):
    monkeypatch.setenv("ZEN_REASONING_BUDGET", "1")
    with pytest.raises(ProviderConfigError):
        body(monkeypatch, A.AnthropicProvider, {"reasoning_budget": {"judge": "off"}}, "judge")
    assert body(monkeypatch, A.AnthropicProvider, {"reasoning_budget": {"judge": False}, "reasoning_off": "between_tools"}, "judge")["thinking"] == {"type": "between_tools"}
    with pytest.raises(ValueError):
        body(monkeypatch, A.OpenAICompatProvider, {"reasoning_budget": {"judge": "tiny"}}, "judge")
