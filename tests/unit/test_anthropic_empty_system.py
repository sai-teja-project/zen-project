import asyncio
from zen.providers import adapters
from zen.providers.base import make_provider, LLMRequest, Message


def _body(system):
    cap = {}
    async def fake(url, headers, body, timeout=300):
        cap["body"] = body; return {"content": [{"type": "text", "text": "x"}], "usage": {}, "model": "m"}
    orig = adapters._post; adapters._post = fake
    try:
        asyncio.run(make_provider("engine-claude-opus-cached")._call(LLMRequest(system=system, messages=[Message(role="user", content="hi")], tools=[], stage="canary", max_tokens=10, metadata={})))
    finally: adapters._post = orig
    return cap["body"]


def test_empty_system_sends_no_system_block_with_cache_control():
    assert "system" not in _body("") and "system" not in _body("   ")


def test_real_system_keeps_the_cache_marker():
    b = _body("You are an agent."); assert b["system"][0]["cache_control"] == {"type": "ephemeral"}
