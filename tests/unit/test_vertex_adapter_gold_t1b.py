"""GOLD-T1b adapter regressions (owner 2026-11-29): the four Vertex HTTP 400s of GOLD-T1 calls 000/004/006/008 and transport retry."""
import asyncio
import json

import httpx
import pytest

from zen.providers import adapters as A
from zen.providers.base import LLMRequest, Message, ProviderError

TOOLS = [{"name": "book_slot", "description": "d", "parameters": {"type": "object", "properties": {
    "party": {"type": "integer", "enum": [1, 2, 4]}, "mode": {"type": "string", "enum": ["a", "b"]},
    "opts": {"type": "array", "items": {"type": "boolean", "enum": [True, False]}}}}}]


def _vp():
    return A.VertexProvider("t", {"model": "gemini-x", "project": "p", "location": "global", "thinking_level": "HIGH"})


def test_enum_sanitised_to_strings_and_restored():
    sent, back = A.sanitize_enums(TOOLS)
    p = sent[0]["parameters"]["properties"]
    assert p["party"]["enum"] == ["1", "2", "4"] and p["party"]["type"] == "string"
    assert p["opts"]["items"]["enum"] == ["true", "false"]
    assert p["mode"]["enum"] == ["a", "b"] and TOOLS[0]["parameters"]["properties"]["party"]["enum"] == [1, 2, 4]   # input untouched
    assert all(isinstance(v, str) for v in p["party"]["enum"] + p["opts"]["items"]["enum"])
    assert A.restore_enums("book_slot", {"party": "2", "mode": "a", "opts": ["true"]}, back) == {"party": 2, "mode": "a", "opts": [True]}
    assert A.restore_enums("other", {"party": "2"}, back) == {"party": "2"}


def test_parallel_function_responses_grouped():
    msgs = [Message(role="user", content="hi"),
            Message(role="assistant", content="", tool_calls=[{"id": "c1", "name": "f", "arguments": {}}, {"id": "c2", "name": "g", "arguments": {}}]),
            Message(role="tool", content='{"ok": 1}', tool_call_id="c1"), Message(role="tool", content='{"ok": 2}', tool_call_id="c2"),
            Message(role="assistant", content="done")]
    c = _vp()._contents(LLMRequest(system="s", messages=msgs))
    calls = [p for p in c[1]["parts"] if "functionCall" in p]
    assert [x["role"] for x in c] == ["user", "model", "user", "model"]
    assert len(c[2]["parts"]) == len(calls) == 2
    assert [p["functionResponse"]["name"] for p in c[2]["parts"]] == ["f", "g"] and "_fr" not in c[2]


def test_sequential_single_responses_not_merged_across_turns():
    msgs = [Message(role="assistant", content="", tool_calls=[{"id": "c1", "name": "f", "arguments": {}}]),
            Message(role="tool", content="{}", tool_call_id="c1"),
            Message(role="assistant", content="", tool_calls=[{"id": "c2", "name": "g", "arguments": {}}]),
            Message(role="tool", content="{}", tool_call_id="c2")]
    c = _vp()._contents(LLMRequest(system="s", messages=msgs))
    assert [len(x["parts"]) for x in c] == [1, 1, 1, 1]


def test_vertex_call_sends_string_enums_and_restores(monkeypatch):
    seen = {}

    async def fake_post(url, headers, body, timeout):
        seen["body"] = body
        return {"candidates": [{"content": {"parts": [{"functionCall": {"name": "book_slot", "args": {"party": "4"}}}]}, "finishReason": "STOP"}],
                "usageMetadata": {}, "modelVersion": "gemini-x"}
    monkeypatch.setattr(A, "_post", fake_post); monkeypatch.setattr(A.VertexProvider, "_token", lambda self: "tok")
    r = asyncio.run(_vp()._call(LLMRequest(system="s", messages=[Message(role="user", content="x")], tools=TOOLS)))
    enum = seen["body"]["tools"][0]["functionDeclarations"][0]["parameters"]["properties"]["party"]["enum"]
    assert enum == ["1", "2", "4"] and r.tool_calls[0]["arguments"] == {"party": 4}


def test_transport_retry(monkeypatch):
    n = {"k": 0}

    class FakeClient:
        def __init__(self, **kw): pass
        async def __aenter__(self): return self
        async def __aexit__(self, *a): return False
        async def post(self, url, headers=None, json=None):
            n["k"] += 1
            if n["k"] == 1: raise httpx.ConnectError("boom")
            if n["k"] == 2: return httpx.Response(503, text="busy")
            return httpx.Response(200, json={"ok": True})
    monkeypatch.setattr(A.httpx, "AsyncClient", FakeClient)

    async def nosleep(s): pass
    monkeypatch.setattr(asyncio, "sleep", nosleep)
    d = asyncio.run(A._post("u", {}, {}, 1))
    assert d["ok"] is True and n["k"] == 3


def test_transport_retry_gives_up_and_400_not_retried(monkeypatch):
    n = {"k": 0}

    class FakeClient:
        def __init__(self, **kw): pass
        async def __aenter__(self): return self
        async def __aexit__(self, *a): return False
        async def post(self, url, headers=None, json=None):
            n["k"] += 1; return httpx.Response(400, text="bad")
    monkeypatch.setattr(A.httpx, "AsyncClient", FakeClient)
    with pytest.raises(ProviderError) as e:
        asyncio.run(A._post("u", {}, {}, 1))
    assert n["k"] == 1 and not e.value.retryable
