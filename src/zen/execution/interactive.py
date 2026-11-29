"""Bounded interactive (multi-turn) candidate execution (2026-11-20).

For constructs that are genuinely multi-turn (A01.S03 engagement, A03.S03 conditional looping, A03.S06 goal completion
and task recovery), a single response cannot be scored. Here the CANDIDATE occupies the agent seat from the checkpoint
boundary onward:
  - candidate input = the checkpoint's candidate-visible system prompt (Deployer or Zen mode), messages and tools;
  - business execution = a fresh sandbox restored from the checkpoint snapshot (independent per run);
  - the customer = the SAME customer simulator as the source call, reconstructed with its private situation, its notes
    at the boundary turn and everything it had heard; it reacts adaptively to what the candidate actually says
    (no fixed future script is replayed after divergence);
  - bounded: at most `max_turns` candidate turns, or until the candidate ends the call / the customer hangs up.
Recognition is identity (perfect) here so that measurement variance comes from the candidate, not the channel; this is
recorded. Output: a trajectory record for the multi-turn judge (zen.evaluation.multiturn)."""
from __future__ import annotations

import json
from typing import Any

from zen.providers.base import LLMRequest
from zen.schemas.checkpoint import Checkpoint, Message

END = "<end_call/>"


def _customer_from_record(rec: dict[str, Any], boundary_seq: int, client):
    from zen.simulation.engine import Customer, SimulationRecord, SIM_VERSION
    from zen.simulation.situation import build, load, situations_dir
    sit = load(situations_dir() / f"{rec['situation_id']}.yaml"); world = build(sit)
    srec = SimulationRecord(SIM_VERSION, "interactive-eval", sit.id, "")
    cust = Customer(sit, client, srec, list(world.language.automotive_terms_retained_in_english or []))
    heard, n_cust = [], 0
    for e in rec["trace"]["events"]:
        if e["seq"] >= boundary_seq:
            break
        if e["type"] == "agent_generated":
            heard.append("agent: " + (e.get("delivered_text") or e.get("raw_text") or "").replace(END, "").strip())
        elif e["type"] == "customer_speech" and e.get("reference_text"):
            heard.append("you: " + e["reference_text"]); n_cust += 1
    cust.heard = heard
    states = [s for s in rec.get("customer_state") or [] if s.get("turn", 0) < n_cust + 1]
    if states:
        cust.state.update({k: v for k, v in states[-1].items() if k != "turn"})
    return cust, sit, world, srec


async def run_interactive_candidate(cp: Checkpoint, source_record: dict[str, Any], candidate, customer_client,
                                    max_turns: int = 6) -> dict[str, Any]:
    from zen.execution.runner import restore_sandbox as _restore_sandbox   # same snapshot restoration as single-response execution
    ci = cp.candidate_input
    by_id = {e["id"]: e for e in source_record["trace"]["events"]}
    bseq = by_id[cp.boundary_event_id]["seq"]
    cust, sit, world, srec = _customer_from_record(source_record, bseq, customer_client)
    sb = _restore_sandbox(cp)
    msgs = [m for m in ci.messages]
    traj: list[dict[str, Any]] = []
    ended_by = "turn_limit"
    for turn in range(max_turns):
        text, steps = "", 0
        while steps < 5:                                   # tool steps, then speech
            steps += 1
            r = await candidate.complete(LLMRequest(system=ci.system_prompt, messages=msgs, tools=ci.tools, stage="interactive_candidate",
                                                    max_tokens=4000, metadata={"ref": f"{cp.checkpoint_id}-int-{turn}-{steps}"}))
            if r.tool_calls:
                msgs.append(Message(role="assistant", content=r.text or "", tool_calls=r.tool_calls))
                for tc in r.tool_calls:
                    args = tc.get("arguments") if isinstance(tc.get("arguments"), dict) else json.loads(tc.get("arguments") or "{}")
                    out = sb.execute(tc["name"], args)
                    obs = out.result if out.error is None else {"error": out.error}
                    traj.append({"turn": turn, "tool": tc["name"], "arguments": args, "observation": obs, "committed": out.committed})
                    msgs.append(Message(role="tool", content=json.dumps(obs, ensure_ascii=False), tool_call_id=tc.get("id"), name=tc["name"]))
                continue
            text = r.text or ""; break
        msgs.append(Message(role="assistant", content=text))
        traj.append({"turn": turn, "agent": text, "served": getattr(r, "model", None)})
        if END in text:
            ended_by = "candidate"
        spoken = text.replace(END, "").strip()
        if spoken:
            cust.hear(spoken)
        if ended_by == "candidate":
            break
        d = await cust.react(None, len(cust.heard))
        utt = "" if d.get("mode") == "silent" else (d.get("utterance") or "")
        traj.append({"turn": turn, "customer": utt, "mode": d.get("mode")})
        if utt:
            cust.hear(utt, "you")
        if d.get("mode") == "hang_up":
            ended_by = "customer"; break
        msgs.append(Message(role="user", content=utt or "[no input]"))
    return {"checkpoint_id": cp.checkpoint_id, "turns": traj, "ended_by": ended_by, "final_state": sb.state if hasattr(sb, "state") else {},
            "customer_requests": len(srec.requests), "recognition": "identity (measurement isolates the candidate)"}
