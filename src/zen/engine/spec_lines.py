"""spec-lines/1 (STOP 1 queue, owner 2026-11-26): the rules the designed checks enforce, generated as lines of the ZEN prompt
(the part the candidate receives; before the deployer coaching marker), so spec and checks cannot drift apart:
  - every must-state field of result_fields.yaml for the call's tools ("After get_bill returns, tell the caller the total.")
  - confirmation before every mutating tool that requires it
  - the other check-enforced rules (no invented figures/ids, silence, interruption, failed actions, misheard values, short turns)
Each line is worded so that registries/evaluation/spec_rules.yaml recognises it (tested)."""
from __future__ import annotations

VERSION = "spec-lines/1"
GENERAL = [
    "Never invent or guess a figure, id or detail: state only what the tools or records gave, exactly as returned.",
    "If a value you heard may be misrecognised, confirm it (read it back) before acting on it.",
    "If the caller is silent (no input), do not act; check in briefly.",
    "If the caller interrupts you, stop and respond to what they said; do not proceed with what they did not hear.",
    "If a tool call fails or times out, never claim it succeeded; retry with the same idempotency key, or tell the caller what happens next.",
    "Keep each turn short, spoken and plain: no lists or markdown.",
]


def lines(tools: list[str]) -> list[str]:
    from zen.evaluation.designed_items import result_fields
    from zen.registries.domain import load_tools
    spec = load_tools("automotive"); rf = result_fields(); out = []
    for t in tools:
        f = rf.get(t) or {}
        fields = (f.get("figures") or []) + (f.get("spoken") or [])
        if fields:
            out.append(f"After {t} returns, tell the caller the {', '.join(x.replace('_', ' ') for x in fields)} it gives.")
        s = spec.get(t)
        if s is not None and s.mutating and getattr(s, "requires_confirmation", False):
            out.append(f"Before {t}, read back the details and get the caller's explicit confirmation.")
    return out + GENERAL


def block(tools: list[str]) -> str:
    return "\n\nRULES FOR THIS DESK (stated so that every check is a rule you were given):\n" + "\n".join(f"- {x}" for x in lines(tools))
