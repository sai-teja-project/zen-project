"""File-based handoff provider: an out-of-process author (e.g. Claude Code working interactively) acts as
the generation model. The engine writes the exact request; the author writes the response; the engine then
ingests it through the normal parse -> validate -> replay path. Nothing is special-cased downstream.

Layout: data/handoff/<profile>/<request_key>.prompt.md   (written by the engine)
        data/handoff/<profile>/<request_key>.response.json (written by the author)
"""
from __future__ import annotations

import json

from zen.paths import DATA
from zen.providers.base import LLMRequest, LLMResponse, Provider, ProviderError, register
from zen.providers.mock import estimate_tokens
from zen.schemas.checkpoint import Usage


@register("handoff")
class HandoffProvider(Provider):
    async def _call(self, req: LLMRequest) -> LLMResponse:
        d = DATA / "handoff" / self.profile
        d.mkdir(parents=True, exist_ok=True)
        key = req.metadata.get("ref") or req.cache_key(self.profile)[:16]
        resp = d / f"{key}.response.json"
        if not resp.exists():
            (d / f"{key}.prompt.md").write_text(f"# SYSTEM\n{req.system}\n\n# USER\n" + "\n\n".join(m.content for m in req.messages), encoding="utf-8")
            (d / f"{key}.meta.json").write_text(json.dumps(req.metadata.get("config", {}), ensure_ascii=False, indent=1))
            raise ProviderError(f"handoff_pending: write {resp}", retryable=False)
        text = resp.read_text(encoding="utf-8")
        prompt = req.system + "".join(m.content for m in req.messages)
        return LLMResponse(text=text, tool_calls=[], usage=Usage(input_tokens=estimate_tokens(prompt), output_tokens=estimate_tokens(text)),
                           model=self.cfg.get("author", "claude-code"), profile=self.profile, raw={"handoff_file": str(resp)})
