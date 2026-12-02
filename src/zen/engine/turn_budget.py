"""turn-budget/1 (owner 2026-12-01, screening diagnosis of the hi-IN baseline): the turn cap and the closing turn, from the production distribution.

Evidence (screening P2602-001 baseline): 4 of its first 12 agent turns went to the opening, a wait filler and a planned silence; the caller said
"cancel it" only at turn 12, the cap; the forced closing then told the customer the booking was NOT cancelled. Three defects:
1. the cap was a constant (12 agent turns) unrelated to the ref2 distribution;
2. turns consumed by planned beats (silence, barge-in, wait filler) counted against it;
3. a call at the cap with its goal action pending was closed with "no tool calls", contradicting the caller's last request.
Fix: the cap is ceil(p90 of production call length in turns / 2) per language, beat turns do not count, and at the cap a pending goal action gets
up to GRACE_TURNS more agent turns before any closing. A closing never tells the caller to call again for an action the caller asked for."""
from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path

VERSION = "turn-budget/1"
REF2 = Path(__file__).resolve().parents[3] / "registries/linguistic/production_aggregates/ref2_reference_v2.json"
FREE_BEATS = frozenset({"silence", "barge_in", "filler_wait"})      # beats that consume an agent turn without advancing the business
GRACE_TURNS = 3                                                     # propose, caller yes, action: at most this many turns past the cap
LEGACY_FALLBACK = 12                                                # only if the reference file is missing; reported, never silent


@lru_cache(maxsize=4)
def ref_p90_turns(language: str) -> float | None:
    try:
        ref = json.loads(REF2.read_text())["reference"][(language or "")[:2]]["stats"]["call_length_turns.p90"]["value"]
        return float(ref)
    except (OSError, KeyError, ValueError, TypeError):
        return None


def agent_turn_cap(language: str) -> int:
    p90 = ref_p90_turns(language)
    return math.ceil(p90 / 2) if p90 else LEGACY_FALLBACK


def free_turns(beats: list[dict]) -> int:
    """agent turns consumed by planned beats (each silence also costs the agent turn that answers it)."""
    return sum(2 if b.get("kind") == "silence" else 1 for b in beats if b.get("kind") in FREE_BEATS and b.get("done"))


def may_continue(agent_turns: int, free: int, cap: int, goal_pending: bool, drop_planned: bool, extra_used: int) -> tuple[bool, bool]:
    """(continue?, is_grace). Inside the cap: continue. At the cap: only while a goal action is pending, no drop is planned and the grace is unused."""
    if agent_turns - free < cap: return True, False
    if goal_pending and not drop_planned and extra_used < GRACE_TURNS: return True, True
    return False, False


def closing_note(ended_by: str, goal_pending: bool) -> str:
    who = "The caller is ending the call. " if ended_by == "customer" else "This is the last turn of the call. "
    tail = (" Say plainly what has not been done yet and what happens next; do not ask the customer to call again for something they just asked you to do."
            if goal_pending and ended_by == "turn_cap" else "")
    return who + "Give one short closing line now and end it with {END}; no new questions and no tool calls." + tail
