"""stt-first/1 (v2.5 A7, owner 2026-11-28): for every stt_confusion step, CODE produces the misheard value before authoring.
- clean value: from this call's precomputed lookups / records (hidden metadata: side["stt_first"], never in the agent-visible context);
- heard value: stt_channel.confuse(clean) (deterministic, the same rule replay applies);
- the sandbox outcome of the planned lookup on the HEARD value is precomputed (typically not_found or a mismatched record), so a
  lookup on the misheard value replays exactly, and asking the caller to repeat stays a valid path.
The author is told only what the agent hears; the caller still says the clean value (it is the caller's own number)."""
from __future__ import annotations

from typing import Any

VERSION = "stt-first/1"


def premishear(plan: dict, precomp: dict, state: dict, language: str, sandbox) -> dict[str, dict[str, Any]]:
    """{condition: {slot, clean, heard, lookups: {tool: {arguments, returns}}}}; conditions whose value cannot be confused are left out
    (the caller drops them as infeasible before any spend)."""
    from zen.engine.planted_lines import _value
    from zen.simulation.stt_channel import confuse
    out = {}
    for c in plan.get("conditions") or []:
        if not c["condition"].startswith("stt_confusion:"):
            continue
        slot = c["condition"].split(":", 1)[1]
        clean = _value(slot, precomp, state)
        heard = confuse(str(clean), language) if clean is not None else None
        if not heard or heard == str(clean):
            continue
        looks = {}
        for t, x in precomp.items():
            a = x.get("arguments") or {}
            if any(str(v) == str(clean) for v in a.values()):
                a2 = {k: (heard if str(v) == str(clean) else v) for k, v in a.items()}
                looks[t] = {"arguments": a2, "returns": sandbox.execute(t, a2).payload()}
        out[c["condition"]] = {"slot": slot, "clean": str(clean), "heard": heard, "lookups": looks}
    return out


def agent_view(pre: dict) -> dict:
    """What the author may show as agent-visible: the heard form and the heard-value lookup results, never the clean value."""
    return {f"{t} on the misheard {v['slot']} ({v['heard']})": {"arguments": x["arguments"], "returns": x["returns"]}
            for v in pre.values() for t, x in v["lookups"].items()}


def block(pre: dict) -> str:
    if not pre:
        return ""
    L = [f"- {v['slot']}: the customer says their real value; the agent's recogniser hears «{v['heard']}». In the agent's turns and tool calls "
         f"the agent knows ONLY «{v['heard']}» until the customer repeats or confirms it (read it back, or look it up and get the result below)."
         for v in pre.values()]
    return "\n\nWHAT THE AGENT HEARS (computed by the system before you write; the customer view keeps the real value):\n" + "\n".join(L)
