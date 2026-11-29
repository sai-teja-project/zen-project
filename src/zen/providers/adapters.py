"""HTTP adapters: OpenAI-compatible (incl. self-hosted open-weight endpoints), Anthropic Messages, Gemini.

Message serialisation follows each provider's native tool-calling format. The neutral message model
is the one used by Zen Harness (`role`, `content`, `tool_calls[{id,name,arguments}]`, `tool_call_id`).
"""
from __future__ import annotations

import json
import os
from typing import Any

import httpx

from zen.providers import hygiene, reasoning
from zen.providers.base import LLMRequest, LLMResponse, Provider, ProviderError, register
from zen.schemas.checkpoint import Usage

RETRYABLE = {408, 409, 425, 429, 500, 502, 503, 504, 529}


async def _post(url: str, headers: dict[str, str], body: dict[str, Any], timeout: float) -> dict[str, Any]:
    try:
        async with httpx.AsyncClient(timeout=timeout) as c:
            r = await c.post(url, headers=headers, json=body)
    except httpx.HTTPError as e:
        raise ProviderError(f"transport error: {type(e).__name__}", retryable=True) from e
    if r.status_code >= 400:
        raise ProviderError(f"HTTP {r.status_code}: {r.text[:300]}", retryable=r.status_code in RETRYABLE, status=r.status_code)
    d = r.json()
    if isinstance(d, dict):
        d["_http"] = routing_headers(r.headers)
    return d


def routing_headers(h) -> dict[str, Any]:
    """Serving metadata a proxy exposes. api_base is reduced to host + model path (no project/account ids)."""
    import re as _re
    base = h.get("x-litellm-model-api-base") or ""
    host = _re.sub(r"^https?://", "", base).split("/")[0]
    m = _re.search(r"models/[^/:?]+", base) if base else None
    cost = h.get("x-litellm-response-cost")
    return {"model_group": h.get("x-litellm-model-group"), "api_host": host or None, "api_model_path": m.group(0) if m else None,
            "deployment_id": (h.get("x-litellm-model-id") or "")[:16] or None,
            "proxy_cost_usd": float(cost) if cost not in (None, "") else None}


@register("openai_compat")
class OpenAICompatProvider(Provider):
    def _messages(self, req: LLMRequest) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = [{"role": "system", "content": req.system}]
        for m in req.messages:
            if m.role == "assistant":
                d: dict[str, Any] = {"role": "assistant", "content": m.content or None}
                if m.tool_calls:
                    d["tool_calls"] = [{"id": c["id"], "type": "function",
                                        "function": {"name": c["name"], "arguments": json.dumps(c.get("arguments", {}), ensure_ascii=False)}}
                                       for c in m.tool_calls]
                out.append(d)
            elif m.role == "tool":
                out.append({"role": "tool", "tool_call_id": m.tool_call_id, "content": m.content})
            else:
                out.append({"role": m.role, "content": m.content})
        return out

    async def _call(self, req: LLMRequest) -> LLMResponse:
        hygiene.check_tools(self.model, req.tools)
        body: dict[str, Any] = {"model": self.model, "messages": self._messages(req),
                                "max_tokens": min(req.max_tokens, self.cfg.get("output_cap", req.max_tokens)), **self.params}
        if req.temperature is not None:
            body["temperature"] = req.temperature
        if req.seed is not None and self.cfg.get("supports_seed", True):
            body["seed"] = req.seed
        if req.tools:
            body["tools"] = [{"type": "function", "function": t} for t in req.tools]
        if req.json_schema and self.cfg.get("structured_output", True):
            body["response_format"] = {"type": "json_schema", "json_schema": {"name": "output", "schema": req.json_schema}}
        reasoning.openai_compat(body, self.cfg, req.stage)
        headers = {"Authorization": f"Bearer {self.api_key()}"} if self.cfg.get("api_key_env") else {}
        d = await _post(self.cfg["base_url"].rstrip("/") + "/chat/completions", headers, body, self.cfg.get("timeout_s", 180))
        msg = d["choices"][0]["message"]
        calls = []
        for c in msg.get("tool_calls") or []:
            try:
                args = json.loads(c["function"].get("arguments") or "{}")
            except json.JSONDecodeError:
                args = {"__unparseable__": c["function"].get("arguments")}
            calls.append({"id": c.get("id", ""), "name": c["function"]["name"], "arguments": args})
        u = d.get("usage") or {}
        usage = Usage(input_tokens=u.get("prompt_tokens", 0), output_tokens=u.get("completion_tokens", 0),
                      cached_tokens=(u.get("prompt_tokens_details") or {}).get("cached_tokens", 0) or 0,
                      reasoning_tokens=(u.get("completion_tokens_details") or {}).get("reasoning_tokens", 0) or 0)
        if not msg.get("content") and not calls:
            fr = d["choices"][0].get("finish_reason")
            e = ProviderError(f"empty completion (finish_reason={fr}, completion_tokens={usage.output_tokens}, "
                              f"reasoning_tokens={usage.reasoning_tokens})", retryable=fr == "length")
            e.length_exhausted = fr == "length"          # retry-budget/1: the client retries once with a doubled token limit
            raise e
        return LLMResponse(text=msg.get("content") or "", tool_calls=calls, usage=usage, model=d.get("model", self.model), profile=self.profile, raw=d)


@register("anthropic")
class AnthropicProvider(Provider):
    def _messages(self, req: LLMRequest) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []

        def push(role: str, block: dict[str, Any]) -> None:
            if out and out[-1]["role"] == role:
                out[-1]["content"].append(block)
            else:
                out.append({"role": role, "content": [block]})

        for m in req.messages:
            if m.role == "assistant":
                if m.content:
                    push("assistant", {"type": "text", "text": m.content})
                for c in m.tool_calls:
                    push("assistant", {"type": "tool_use", "id": c["id"], "name": c["name"], "input": c.get("arguments", {})})
            elif m.role == "tool":
                push("user", {"type": "tool_result", "tool_use_id": m.tool_call_id, "content": m.content})
            else:
                push("user", {"type": "text", "text": m.content})
        return out

    async def _call(self, req: LLMRequest) -> LLMResponse:
        system: Any = req.system
        if self.cfg.get("prompt_caching", True):
            # cache-layout/1 (2026-11-24): breakpoint after the per-call stable prefix; per-turn text follows uncached.
            # Before, one block held both, so every customer turn wrote the cache and none read it (hi10: 618k written, 0 read).
            # The joined text is byte-identical. ZEN_CACHE_LAYOUT=0 restores the single block.
            n = req.stable_prefix
            split = n is not None and 0 < n < len(req.system) and os.environ.get("ZEN_CACHE_LAYOUT", "1") != "0"
            system = [{"type": "text", "text": req.system[:n] if split else req.system, "cache_control": {"type": "ephemeral"}}]
            if split:
                system.append({"type": "text", "text": req.system[n:]})
        body: dict[str, Any] = {"model": self.model, "system": system, "messages": self._messages(req), "max_tokens": req.max_tokens, **self.params}
        # Current Claude models reject sampling parameters; through the LiteLLM proxy a request carrying temperature was
        # silently served by a DIFFERENT model (gemini-3.6-flash fallback, verified 2026-11-18). Omit when configured.
        if req.temperature is not None and not self.cfg.get("omit_sampling"):
            body["temperature"] = req.temperature
        if req.tools:
            body["tools"] = [{"name": t["name"], "description": t.get("description", ""), "input_schema": t["parameters"]} for t in req.tools]
        reasoning.anthropic(body, self.cfg, req.stage)
        headers = {"x-api-key": self.api_key(), "anthropic-version": self.cfg.get("api_version", "2023-06-01")}
        d = await _post(self.cfg.get("base_url", "https://api.anthropic.com/v1").rstrip("/") + "/messages", headers, body, self.cfg.get("timeout_s", 300))
        text, calls = [], []
        for b in d.get("content", []):
            if b["type"] == "text":
                text.append(b["text"])
            elif b["type"] == "tool_use":
                calls.append({"id": b["id"], "name": b["name"], "arguments": b.get("input", {})})
        u = d.get("usage") or {}
        usage = Usage(input_tokens=u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0),
                      output_tokens=u.get("output_tokens", 0), cached_tokens=u.get("cache_read_input_tokens", 0) or 0,
                      cache_write_tokens=u.get("cache_creation_input_tokens", 0) or 0,
                      reasoning_tokens=(u.get("output_tokens_details") or {}).get("thinking_tokens", 0) or 0)
        return LLMResponse(text="".join(text), tool_calls=calls, usage=usage, model=d.get("model", self.model), profile=self.profile, raw=d)


@register("gemini")
class GeminiProvider(Provider):
    """Native generateContent with function calling (same shape as Zen Harness GeminiAgentAdapter)."""

    def _contents(self, req: LLMRequest) -> list[dict[str, Any]]:
        out = []
        names: dict[str, str] = {}
        for m in req.messages:
            if m.role == "assistant":
                parts: list[dict[str, Any]] = [{"text": m.content}] if m.content else []
                for c in m.tool_calls:
                    names[c["id"]] = c["name"]
                    part: dict[str, Any] = {"functionCall": {"name": c["name"], "args": c.get("arguments", {})}}
                    if c.get("thought_signature"):
                        part["thoughtSignature"] = c["thought_signature"]
                    parts.append(part)
                out.append({"role": "model", "parts": parts})
            elif m.role == "tool":
                try:
                    resp = json.loads(m.content)
                except json.JSONDecodeError:
                    resp = {"content": m.content}
                if not isinstance(resp, dict):
                    resp = {"content": resp}
                out.append({"role": "user", "parts": [{"functionResponse": {"name": m.name or names.get(m.tool_call_id or "", "tool"), "response": resp}}]})
            else:
                out.append({"role": "user", "parts": [{"text": m.content}]})
        return out

    async def _call(self, req: LLMRequest) -> LLMResponse:
        gen: dict[str, Any] = {"maxOutputTokens": req.max_tokens, **self.params}
        if req.temperature is not None:
            gen["temperature"] = req.temperature
        if req.json_schema and not req.tools:
            gen["responseMimeType"] = "application/json"
        reasoning.gemini(gen, self.cfg, req.stage)
        body: dict[str, Any] = {"systemInstruction": {"parts": [{"text": req.system}]}, "contents": self._contents(req), "generationConfig": gen}
        if req.tools:
            body["tools"] = [{"functionDeclarations": req.tools}]
        base = self.cfg.get("base_url", "https://generativelanguage.googleapis.com/v1beta").rstrip("/")
        d = await _post(f"{base}/models/{self.model}:generateContent", {"x-goog-api-key": self.api_key()}, body, self.cfg.get("timeout_s", 300))
        try:
            parts = d["candidates"][0]["content"].get("parts", [])
        except (KeyError, IndexError) as e:
            raise ProviderError("malformed Gemini response", retryable=True) from e
        text, calls = [], []
        for i, p in enumerate(parts):
            if isinstance(p.get("text"), str) and not p.get("thought"):
                text.append(p["text"])
            if "functionCall" in p:
                fc = p["functionCall"]
                calls.append({"id": fc.get("id") or f"call_{i}", "name": fc["name"], "arguments": fc.get("args", {}),
                              **({"thought_signature": p["thoughtSignature"]} if p.get("thoughtSignature") else {})})
        u = d.get("usageMetadata") or {}
        usage = Usage(input_tokens=u.get("promptTokenCount", 0), output_tokens=u.get("candidatesTokenCount", 0) + u.get("thoughtsTokenCount", 0),
                      cached_tokens=u.get("cachedContentTokenCount", 0))
        return LLMResponse(text="".join(text), tool_calls=calls, usage=usage, model=self.model, profile=self.profile, raw=d)


@register("vertex")
class VertexProvider(GeminiProvider):
    """vertex-direct/1 (v2.5 fix 7, owner 2026-11-28): Vertex AI generateContent with the service account named by
    GOOGLE_APPLICATION_CREDENTIALS (google-auth reads the file; Zen never reads, prints or copies it). Thinking: thinkingLevel only
    (LOW by default, MEDIUM where the profile's thinking_level_by_stage says so); never thinking_budget, MINIMAL or temperature.
    Every call goes through the shared client (spend guard + api_ledger.jsonl). Served model = response modelVersion."""
    _creds = None

    def check_identity(self, raw: dict[str, Any]) -> dict[str, Any]:
        return dict((raw or {}).get("_identity") or {})          # direct route: the served model is the response's modelVersion

    def _token(self) -> str:
        import os as _os
        if not _os.environ.get("GOOGLE_APPLICATION_CREDENTIALS"):
            raise ProviderError("vertex: GOOGLE_APPLICATION_CREDENTIALS is not set (source ~/.litellm.env)")
        import google.auth
        from google.auth.transport.requests import Request
        if VertexProvider._creds is None:
            VertexProvider._creds, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/cloud-platform"])
        if not VertexProvider._creds.valid:
            VertexProvider._creds.refresh(Request())
        return VertexProvider._creds.token

    async def _call(self, req: LLMRequest) -> LLMResponse:
        lvl = (self.cfg.get("thinking_level_by_stage") or {}).get(req.stage) or self.cfg.get("thinking_level", "LOW")
        if str(lvl).upper() not in ("LOW", "MEDIUM", "HIGH"):
            raise ProviderError(f"vertex: thinking level {lvl!r} not allowed (never MINIMAL / thinking_budget)")
        gen: dict[str, Any] = {"maxOutputTokens": req.max_tokens, "thinkingConfig": {"thinkingLevel": str(lvl).upper()}}
        if req.json_schema and not req.tools:
            gen["responseMimeType"] = "application/json"
        body: dict[str, Any] = {"systemInstruction": {"parts": [{"text": req.system}]}, "contents": self._contents(req), "generationConfig": gen}
        if req.tools:
            body["tools"] = [{"functionDeclarations": req.tools}]
        proj, loc = self.cfg["project"], self.cfg.get("location", "global")
        host = "aiplatform.googleapis.com" if loc == "global" else f"{loc}-aiplatform.googleapis.com"
        url = f"https://{host}/v1/projects/{proj}/locations/{loc}/publishers/google/models/{self.model}:generateContent"
        d = await _post(url, {"Authorization": f"Bearer {self._token()}"}, body, self.cfg.get("timeout_s", 300))
        try:
            parts = d["candidates"][0]["content"].get("parts", [])
        except (KeyError, IndexError) as e:
            raise ProviderError(f"malformed Vertex response (finish={((d.get('candidates') or [{}])[0]).get('finishReason')})", retryable=True) from e
        text = "".join(p["text"] for p in parts if isinstance(p.get("text"), str) and not p.get("thought"))
        u = d.get("usageMetadata") or {}
        usage = Usage(input_tokens=u.get("promptTokenCount", 0), output_tokens=u.get("candidatesTokenCount", 0) + u.get("thoughtsTokenCount", 0),
                      cached_tokens=u.get("cachedContentTokenCount", 0), reasoning_tokens=u.get("thoughtsTokenCount", 0) or 0)
        fin = ((d.get("candidates") or [{}])[0]).get("finishReason")
        d["stop_reason"] = "max_tokens" if fin == "MAX_TOKENS" else fin
        d["_identity"] = {"api_host": host, "api_model_path": f"models/{d.get('modelVersion') or self.model}", "verified_routing": True,
                          "served_model": d.get("modelVersion"), "requested_model": self.model}
        if not text:
            e = ProviderError(f"empty completion (finish={fin}, reasoning_tokens={usage.reasoning_tokens})", retryable=fin == "MAX_TOKENS")
            e.length_exhausted = fin == "MAX_TOKENS"; raise e
        return LLMResponse(text=text, tool_calls=[], usage=usage, model=d.get("modelVersion") or self.model, profile=self.profile, raw=d)
