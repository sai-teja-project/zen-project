"""plant-feasibility/1 (correctness-1 final, owner 2026-12-04, PLANT_AUDIT.json): an stt_confusion plant corrupts a value the CALLER says aloud. When the agent already has that value on its
screen (records on screen in the deployer prompt) it never asks for it, the confusion cannot occur and the plant is reported unrealised (P2801-003: registration on screen of an outbound call).
Offline check on 86 stored stt_confusion plants: 34 are flagged by this rule, 33 of them unrealised and 1 realised (precision 0.97 of 'cannot occur'); the other unrealised plants have other causes.
Pure text; used by the blocking preflight (screen_preflight) and by plan selection (a flagged plan is replaced by the next plan of the same language, by addendum)."""
from __future__ import annotations

import re

VERSION = "plant-feasibility/1"


def records_on_screen(prompt: str) -> str:
    m = re.search(r"records on screen", prompt or "", re.I)
    return (prompt or "")[m.start(): m.start() + 6000] if m else ""


def screen_has(slot: str, prompt: str) -> bool:
    return bool(re.search(r"""['"]%s['"]\s*:""" % re.escape(slot), records_on_screen(prompt)))


def infeasible_plants(plan: dict, agent_prompt: str) -> list[str]:
    """conditions of the plan the agent's own records make impossible."""
    out = []
    for c in plan.get("conditions") or []:
        cond = c.get("condition") or ""
        if cond.startswith("stt_confusion:") and screen_has(cond.split(":", 1)[1], agent_prompt):
            out.append(f"{cond}: the agent already has '{cond.split(':', 1)[1]}' on its screen, so it never asks for it and the confusion cannot occur")
    return out
