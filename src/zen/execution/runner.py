"""Frozen-checkpoint runner: single response or bounded deterministic tool rollout.

Every execution restores its own sandbox from the checkpoint snapshot, so no candidate's actions can
affect another's. No future customer turns are ever fed to the candidate.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
from typing import Any

from zen.domains import load as load_domain
from zen.environment.sandbox import SANDBOX_VERSION, Sandbox, validate_arguments
from zen.providers.base import Client, LLMRequest, ProviderError
from zen.registries.domain import load_tools
from zen.schemas.checkpoint import Checkpoint, ExecutionRecord, Message, ToolInvocation, Usage



def _sha(o: Any) -> str:
    return hashlib.sha256(json.dumps(o, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


def restore_sandbox(cp: Checkpoint) -> Sandbox:
    tools = load_tools(cp.domain)
    names = {t["name"] for t in cp.candidate_input.tools}
    return Sandbox.restore(cp.sandbox_snapshot, {k: v for k, v in tools.items() if k in names}, load_domain(cp.domain).impls)


async def run_checkpoint(cp: Checkpoint, client: Client, *, benchmark_version: str, candidate_label: str,
                         temperature: float | None = 0.0, seed: int | None = 0) -> ExecutionRecord:
    ci = cp.candidate_input
    sb = restore_sandbox(cp)
    tools = load_tools(cp.domain)
    messages = [m.model_copy(deep=True) for m in ci.messages]
    rec = ExecutionRecord(
        run_id=f"RUN-{_sha([cp.checkpoint_id, candidate_label, benchmark_version, seed])}", checkpoint_id=cp.checkpoint_id,
        benchmark_version=benchmark_version, candidate_model=candidate_label, provider=client.p.profile,
        api_params={"temperature": temperature, "seed": seed, **client.p.params}, system_prompt_sha256=_sha(ci.system_prompt),
        tools_sha256=_sha(ci.tools), sandbox_version=SANDBOX_VERSION, seed=seed,
    )
    steps = cp.max_rollout_steps if cp.execution_scope == "tool_rollout" else 1
    usage = Usage()
    for step in range(steps):
        req = LLMRequest(system=ci.system_prompt, messages=messages, tools=ci.tools, temperature=temperature, seed=seed,
                         max_tokens=1024, stage="candidate", metadata={"ref": cp.checkpoint_id, "cache_salt": f"{candidate_label}|{step}"})
        try:
            resp = await client.complete(req)
        except ProviderError as e:
            rec.error = f"provider: {e}"
            break
        usage = usage.add(resp.usage)
        rec.steps.append({"step": step, "text": resp.text, "tool_calls": resp.tool_calls, "model": resp.model})
        if resp.text:
            rec.final_text = (rec.final_text + "\n" + resp.text).strip() if rec.final_text else resp.text
        if not resp.tool_calls:
            break
        messages.append(Message(role="assistant", content=resp.text, tool_calls=resp.tool_calls))
        for call in resp.tool_calls:
            spec = tools.get(call["name"])
            errs = validate_arguments(spec, call.get("arguments") or {}) if spec else [f"unknown tool {call['name']}"]
            inv = ToolInvocation(id=call.get("id", ""), name=call["name"], arguments=call.get("arguments") or {},
                                 valid_schema=not errs, schema_errors=errs)
            if cp.execution_scope == "tool_rollout":
                out = sb.execute(call["name"], call.get("arguments") or {})  # sandbox handles unknown/invalid args
                inv.result, inv.error = out.result, out.error
                payload = {"result": out.result} if out.error is None else {"error": out.error}
                messages.append(Message(role="tool", content=json.dumps(payload, ensure_ascii=False, sort_keys=True),
                                        tool_call_id=inv.id, name=inv.name))
            rec.tool_invocations.append(inv)
        if cp.execution_scope != "tool_rollout":
            # tool-round/1 (owner, 2026-11-27, pilot diagnosis (b)): a tool-first single response (calls, no text) is a legitimate
            # alternative. When every call is read-only, execute them on the boundary sandbox and take the spoken reply once.
            from zen.simulation.opening import v2_on
            if (v2_on() and step == 0 and not resp.text and rec.tool_invocations
                    and all(tools.get(i.name) is not None and not tools[i.name].mutating for i in rec.tool_invocations)):
                for inv in rec.tool_invocations:
                    out = sb.execute(inv.name, inv.arguments)
                    inv.result, inv.error = out.result, out.error
                    payload = {"result": out.result} if out.error is None else {"error": out.error}
                    messages.append(Message(role="tool", content=json.dumps(payload, ensure_ascii=False, sort_keys=True), tool_call_id=inv.id, name=inv.name))
                rec.steps.append({"step": "tool_round", "note": "tool-round/1: read-only calls executed once for the spoken reply"})
                req = LLMRequest(system=ci.system_prompt, messages=messages, tools=ci.tools, temperature=temperature, seed=seed,
                                 max_tokens=1024, stage="candidate", metadata={"ref": cp.checkpoint_id, "cache_salt": f"{candidate_label}|toolround"})
                try:
                    r2 = await client.complete(req)
                    usage = usage.add(r2.usage); rec.steps.append({"step": 1, "text": r2.text, "tool_calls": r2.tool_calls, "model": r2.model})
                    rec.final_text = (r2.text or "").strip()
                except ProviderError as e:
                    rec.error = f"provider: {e}"
            break  # single-response: tool calls are judged on their arguments (read-only ones may run once, above)
    rec.final_state = sb.public_state()
    rec.usage = usage
    return rec


async def run_many(cps: list[Checkpoint], client: Client, **kw: Any) -> list[ExecutionRecord]:
    return await asyncio.gather(*(run_checkpoint(cp, client, **kw) for cp in cps))
