import json

from zen.evaluation.language_checks import analyze, numbers_in
from zen.providers.adapters import AnthropicProvider, GeminiProvider, OpenAICompatProvider
from zen.providers.base import LLMRequest
from zen.schemas.checkpoint import Message


def test_mixed_script_default_convention_passes():
    r = analyze("Sir, आपकी गाड़ी की service हो गई है।", "hi-IN")
    assert r.script_violations() == [] and r.latin_tokens == 2


def test_romanised_hindi_fails():
    assert analyze("aapki gaadi ki service ho gayi hai, kal aa jaiye", "hi-IN").script_violations()


def test_wrong_indic_script_fails():
    assert analyze("உங்க booking ready", "hi-IN").script_violations()


def test_hindi_reply_to_marathi_caller_flagged_despite_same_script():
    rep = analyze("आपकी गाड़ी तैयार है, क्या आप आज आ सकते हैं? मुझे बताइए, नहीं तो कल।", "mr-IN")
    assert rep.script_violations() == [] and rep.language_violations()
    assert analyze("तुमची गाडी तयार आहे, आज येऊ शकाल का? नाही तर उद्या.", "mr-IN").language_violations() == []


def test_markdown_detected_and_numbers_normalised():
    assert analyze("**Total** ₹21,300", "hi-IN").markdown
    assert numbers_in("₹13,80,000 और 9.1%") == {"1380000", "9.1"}


REQ = LLMRequest(system="sys", tools=[{"name": "t", "description": "d", "parameters": {"type": "object", "properties": {}, "required": []}}],
                 messages=[Message(role="user", content="hi"),
                           Message(role="assistant", content="", tool_calls=[{"id": "c1", "name": "t", "arguments": {"a": 1}}]),
                           Message(role="tool", content=json.dumps({"result": {"ok": True}}), tool_call_id="c1", name="t"),
                           Message(role="user", content='<runtime_event type="no_input" duration_ms="5000"/>')])


def test_openai_serialisation():
    m = OpenAICompatProvider("x", {"base_url": "http://x"})._messages(REQ)
    assert m[0]["role"] == "system" and m[2]["tool_calls"][0]["function"]["arguments"] == '{"a": 1}' and m[3]["tool_call_id"] == "c1"


def test_anthropic_serialisation_alternates_roles():
    m = AnthropicProvider("x", {})._messages(REQ)
    assert [x["role"] for x in m] == ["user", "assistant", "user"]
    assert m[2]["content"][0]["type"] == "tool_result" and m[2]["content"][1]["type"] == "text"


def test_gemini_serialisation():
    c = GeminiProvider("x", {})._contents(REQ)
    assert c[1]["parts"][0]["functionCall"]["name"] == "t" and c[2]["parts"][0]["functionResponse"]["response"] == {"result": {"ok": True}}


def test_base_url_env_resolves_and_fails_closed(monkeypatch):
    import pytest
    from zen.providers.adapters import AnthropicProvider
    from zen.providers.base import ProviderConfigError
    cfg = {"base_url_env": "ZEN_TEST_PROXY_URL", "base_url_path": "/v1", "model": "m"}
    monkeypatch.setenv("ZEN_TEST_PROXY_URL", "https://proxy.example/")
    assert AnthropicProvider("p", cfg).cfg["base_url"] == "https://proxy.example/v1"
    assert "base_url" not in cfg  # shared profile config is not mutated
    monkeypatch.delenv("ZEN_TEST_PROXY_URL")
    with pytest.raises(ProviderConfigError):
        AnthropicProvider("p", cfg)


def test_identity_mismatch_is_costed_and_blocks(monkeypatch):
    import asyncio, pytest
    from zen.providers.base import Client, LLMRequest, LLMResponse, Provider, ProviderError, Ledger
    from zen.schemas.checkpoint import Message, Usage

    class P(Provider):
        kind = "anthropic"
        async def _call(self, req):
            return LLMResponse(text="x", tool_calls=[], usage=Usage(input_tokens=1000, output_tokens=100), model="m", profile="p",
                               raw={"id": "abc", "_http": {"model_group": "other", "api_host": "elsewhere", "api_model_path": None}})
    import tempfile, pathlib
    led = Ledger(pathlib.Path(tempfile.mkdtemp()) / "l.jsonl")
    c = Client(P("p", {"model": "m", "expect": {"model_group": "claude-sonnet-anthropic", "api_base_contains": "api.anthropic.com"},
                       "pricing": {"input_per_mtok": 2.0, "output_per_mtok": 10.0}}), ledger=led, max_retries=0)
    with pytest.raises(ProviderError):
        asyncio.run(c.complete(LLMRequest(system="s", messages=[Message(role="user", content="u")], max_tokens=10, stage="t")))
    billed = [r for r in led.rows() if not r.get("error")]
    assert billed and billed[0]["cost_usd"] > 0 and billed[0]["identity"]["verified_routing"] is False


def test_omit_sampling_drops_temperature():
    from zen.providers.adapters import AnthropicProvider
    from zen.providers.base import LLMRequest
    from zen.schemas.checkpoint import Message
    import asyncio
    sent = {}
    async def fake(url, headers, body, timeout):
        sent.update(body); return {"content": [{"type": "text", "text": "ok"}], "usage": {}}
    import zen.providers.adapters as A
    orig = A._post; A._post = fake
    try:
        p = AnthropicProvider("x", {"model": "m", "omit_sampling": True, "api_key_env": None})
        asyncio.run(p._call(LLMRequest(system="s", messages=[Message(role="user", content="u")], temperature=0.9, max_tokens=5)))
    finally:
        A._post = orig
    assert "temperature" not in sent


def test_identity_by_deployment_id_when_headers_absent():
    from zen.providers.adapters import AnthropicProvider
    p = AnthropicProvider("x", {"model": "m", "expect": {"model_group": "g", "api_base_contains": "api.anthropic.com", "deployment_ids": ["good"]}})
    assert p.check_identity({"_http": {"deployment_id": "good"}})["verified_routing"] is True
    assert p.check_identity({"_http": {"deployment_id": "fallback"}})["verified_routing"] is False
    assert p.check_identity({"_http": {"model_group": "g", "api_host": "api.anthropic.com"}})["verified_routing"] is True
