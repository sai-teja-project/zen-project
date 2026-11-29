"""Optional independent semantic audit of validated traces (separate model family, separate cost stage).
Audit results are advisory signals for human review; they never silently change a trace."""
from __future__ import annotations

import asyncio
import json
import random
from typing import Any

from zen.generation.generator import extract_json
from zen.paths import PROMPTS
from zen.providers.base import Client, LLMRequest, ProviderError
from zen.schemas.checkpoint import Message
from zen.schemas.trace import Trace


def _compact(t: Trace) -> dict[str, Any]:
    keep = ("id", "type", "reference_text", "text", "raw_text", "delivered_text", "undelivered_text", "tool_name", "arguments",
            "result", "error", "duration_ms", "stt_errors", "annotations")
    return {"language": t.language, "scenario": t.scenario_id, "terminal_state": t.terminal_state,
            "events": [{k: v for k, v in e.model_dump().items() if k in keep and v not in (None, [], {})} for e in t.events],
            "opportunities": [o.model_dump() for o in t.opportunities]}


async def audit(traces: list[Trace], client: Client, *, sample_rate: float, seed: int) -> list[dict[str, Any]]:
    rng = random.Random(seed)
    chosen = [t for t in traces if rng.random() < sample_rate]
    tpl = (PROMPTS / "semantic_validation" / "audit_v1.md").read_text(encoding="utf-8")

    async def one(t: Trace) -> dict[str, Any]:
        body = tpl.replace("{{language}}", t.language).replace("{{trace}}", json.dumps(_compact(t), ensure_ascii=False))
        try:
            r = await client.complete(LLMRequest(system="Independent auditor. Output only JSON.", messages=[Message(role="user", content=body)],
                                                 temperature=0.0, stage="audit", metadata={"ref": t.trace_id}))
            return {"trace_id": t.trace_id, "auditor": f"{client.p.profile}:{r.model}", **extract_json(r.text)}
        except (ProviderError, ValueError) as e:
            return {"trace_id": t.trace_id, "auditor": client.p.profile, "verdict": "audit_error", "error": str(e)[:300]}

    return await asyncio.gather(*(one(t) for t in chosen))


def mock_audit(req: Any, cfg: dict[str, Any]) -> dict[str, Any]:
    """Mock auditor: returns a fixed 'needs_review' so nothing is ever auto-approved offline."""
    return {"text": json.dumps({"scores": {}, "problems": [{"criterion": "naturalness", "event_ids": [],
                                                            "note": "mock auditor: native-speaker review required"}],
                                "verdict": "needs_review"})}
