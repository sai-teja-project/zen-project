"""Adapter: export frozen checkpoints in the shape Zen Harness's `GeminiAgentAdapter.generate_turn`
consumes: zen_prompt (system), model_visible_tools [{name, description, input_schema}], messages
[{role, content, tool_calls?, tool_call_id?, name?}] with tool content as a JSON string.

Only the candidate-visible payload is exported. This module does not import the harness.
"""
from __future__ import annotations

from typing import Any

from zen.schemas.checkpoint import Checkpoint

HARNESS_EXPORT_SCHEMA = "zen-harness-turn/1"


def to_harness(cp: Checkpoint) -> dict[str, Any]:
    ci = cp.candidate_input
    msgs = []
    for m in ci.messages:
        d: dict[str, Any] = {"role": m.role, "content": m.content}
        if m.tool_calls:
            d["tool_calls"] = [{"id": c["id"], "name": c["name"], "arguments": c.get("arguments", {})} for c in m.tool_calls]
        if m.tool_call_id:
            d["tool_call_id"], d["name"] = m.tool_call_id, m.name
        msgs.append(d)
    return {"schema": HARNESS_EXPORT_SCHEMA, "checkpoint_id": cp.checkpoint_id, "interface_version": ci.interface_version,
            "execution_scope": cp.execution_scope, "zen_prompt": ci.system_prompt,
            "model_visible_tools": [{"name": t["name"], "description": t.get("description", ""), "input_schema": t["parameters"]} for t in ci.tools],
            "messages": msgs}
