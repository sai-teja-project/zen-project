"""Mock provider for tests, dry runs and the local demo. Behaviour is a pluggable handler (dotted path).

Mock outputs are deterministic programs, not model behaviour. Results produced with them say nothing
about any real model's quality.
"""
from __future__ import annotations

import importlib
from typing import Any, Callable

from zen.providers.base import LLMRequest, LLMResponse, Provider, ProviderError, register
from zen.schemas.checkpoint import Usage


def _resolve(path: str) -> Callable[[LLMRequest, dict[str, Any]], dict[str, Any]]:
    mod, fn = path.split(":")
    return getattr(importlib.import_module(mod), fn)


def estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)


@register("mock")
class MockProvider(Provider):
    async def _call(self, req: LLMRequest) -> LLMResponse:
        handler = _resolve(self.cfg["handler"])
        out = handler(req, self.cfg)
        if out.get("error"):
            raise ProviderError(out["error"], retryable=False)
        prompt_text = req.system + "".join(m.content for m in req.messages)
        usage = Usage(input_tokens=estimate_tokens(prompt_text), output_tokens=estimate_tokens(out.get("text", "")))
        return LLMResponse(text=out.get("text", ""), tool_calls=out.get("tool_calls", []), usage=usage,
                           model=f"mock:{self.cfg['handler'].split(':')[1]}", profile=self.profile, raw={"mock": True})
