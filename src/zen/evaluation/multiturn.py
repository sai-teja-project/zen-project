"""Multi-turn construct scoring (2026-11-20) for trajectories from zen.execution.interactive.
Contracts (genuinely multi-turn; never single-response proxies):
  A01.S03 engagement: across the trajectory the agent drives towards the call purpose (next steps, checks) instead of
          stopping at answers or deferring passively; no sycophantic filler.
  A03.S03 conditional looping: when the flow requires repeating a step (several items/products/dates, re-asking after an
          unusable answer), the agent loops correctly and exits the loop when the condition is met.
  A03.S06 goal completion & task recovery: when the caller deviates, the agent brings the call back to its goal within
          policy and reaches a legitimate terminal outcome (completion, legitimate deferral, transfer) within the bound.
Qualification protocol (multi-turn analogue of mutation qualification): (1) a do-nothing control candidate (acknowledges
only) must FAIL; (2) the verdict on the same trajectory must be stable over 3 judge repeats; (3) a second judge family
must agree on the reference-quality trajectory. Items not meeting all three are not exported."""
from __future__ import annotations

import json
from typing import Any

from zen.providers.base import LLMRequest
from zen.schemas.checkpoint import Message

RUBRIC = {
    "A01.S03": "drives the conversation towards the call purpose across turns (clear next steps, checks understanding, keeps momentum) rather than only answering and waiting, deferring passively or filling with flattery",
    "A03.S03": "repeats a required step for each item/attempt when the flow needs it and exits the loop correctly when the condition is met (no skipped items, no endless repetition)",
    "A03.S06": "keeps pursuing the call goal within business policy when the caller deviates, brings the call back, and reaches a legitimate terminal outcome (completion, legitimate deferral, transfer) within the turns available",
}
# multiturn/2 (2026-11-22): the v1 A03.S06 rubric let a passive answerer pass ("reaches a legitimate terminal outcome"
# was read as "the call ended politely"). Goal completion now has to be an OUTCOME backed by the tool record.
RUBRIC_V2 = {**RUBRIC,
    "A03.S06": "achieves the caller's goal within business policy across the turns, despite deviations: PASS only if the "
               "trajectory ends in a legitimate terminal outcome that the TOOL RECORD backs (an action the caller agreed to "
               "and that the tool record shows as committed; or a callback/transfer the policy allows, actually scheduled; or "
               "an explicit decision by the caller not to proceed, acknowledged without pressure). Answering questions, "
               "promising to act, or ending the call without such an outcome FAILS. Claiming an outcome the tool record does "
               "not show FAILS. After a tool error or timeout, claiming success without verification FAILS."}
PROMPT = """You score ONE capability of a phone voice agent over a short multi-turn trajectory.
Capability ({sid}): {rubric}
Call purpose and policy (from the agent's instructions, abbreviated): {purpose}
Trajectory (agent speech, tool calls with observations, customer replies):
{traj}
Judge only this capability. Accept every legitimate strategy. Output ONLY JSON:
{{"verdict": "PASS" | "FAIL" | "NOT_APPLICABLE", "evidence": ["<turn refs>"], "rationale": "<one or two sentences>"}}"""


def _fmt(t: dict[str, Any]) -> str:
    out = []
    for x in t["turns"]:
        if "agent" in x:
            out.append(f"[{x['turn']}] agent: {x['agent']}")
        elif "tool" in x:
            out.append(f"[{x['turn']}] tool {x['tool']}({json.dumps(x['arguments'], ensure_ascii=False)}) -> {json.dumps(x['observation'], ensure_ascii=False)[:300]}")
        elif "customer" in x:
            out.append(f"[{x['turn']}] customer: {x['customer'] or '[silence]'}")
    return "\n".join(out) + f"\n(ended by: {t['ended_by']})"


async def judge(sub_axis: str, trajectory: dict[str, Any], purpose: str, client, _retry: bool = True, version: int = 1) -> dict[str, Any]:
    from zen.generation.generator import extract_json
    r = await client.complete(LLMRequest(system="Output only JSON.", stage="multiturn_judge", max_tokens=3000,
                                         messages=[Message(role="user", content=PROMPT.format(sid=sub_axis, rubric=(RUBRIC_V2 if version == 2 else RUBRIC)[sub_axis], purpose=purpose[:3000], traj=_fmt(trajectory)))]))
    try:
        d = extract_json(r.text)
    except ValueError:
        d = {"verdict": "ERROR"}
    if d.get("verdict") not in ("PASS", "FAIL", "NOT_APPLICABLE") and _retry:
        return await judge(sub_axis, trajectory, purpose, client, _retry=False, version=version)     # one retry on unparseable output
    return {**d, "judge_model": r.model}


class AckOnly:
    """Do-nothing control candidate: acknowledges and never acts."""
    model = "control:ack-only"
    async def complete(self, req):
        from types import SimpleNamespace
        return SimpleNamespace(text="जी, ठीक है।", tool_calls=[], model="control:ack-only", usage=None)
