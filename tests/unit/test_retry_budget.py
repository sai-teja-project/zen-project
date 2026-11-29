"""retry-budget/1 (FINAL PLAN A8): an empty completion that ran out of tokens on reasoning is retried once with a doubled limit."""
import asyncio
from types import SimpleNamespace

import pytest
from zen.providers.base import Client, LLMRequest, LLMResponse, ProviderError, Usage
from zen.schemas.checkpoint import Message


class Fake:
    kind, profile = "mock", "fake"

    def __init__(self, fail_times):
        self.cfg = {"generation_max_tokens": 16000}; self.seen = []; self.fail_times = fail_times

    def worst_case_cost(self, req): return 0.0
    def cost(self, u): return 0.0
    def check_identity(self, raw): return {}

    async def _call(self, req):
        self.seen.append(req.max_tokens)
        if len(self.seen) <= self.fail_times:
            e = ProviderError("empty completion (finish_reason=length)", retryable=True); e.length_exhausted = True; raise e
        return LLMResponse(text="ok", tool_calls=[], usage=Usage(), model="m", profile="fake", raw={})


def _req():
    return LLMRequest(system="s", messages=[Message(role="user", content="x")], max_tokens=8000, stage="kat_writer")


def test_retries_once_with_doubled_limit(monkeypatch):
    monkeypatch.setattr(asyncio, "sleep", lambda *_: asyncio.sleep(0) if False else _noop())
    f = Fake(1); c = Client(f, max_retries=3)
    assert asyncio.run(c.complete(_req())).text == "ok" and f.seen == [8000, 16000]


def test_gives_up_after_the_doubled_retry(monkeypatch):
    monkeypatch.setattr(asyncio, "sleep", lambda *_: _noop())
    f = Fake(5); c = Client(f, max_retries=3)
    with pytest.raises(ProviderError):
        asyncio.run(c.complete(_req()))
    assert f.seen == [8000, 16000]


async def _noop():
    return None
