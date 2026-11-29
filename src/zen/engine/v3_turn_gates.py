"""per-turn-gates/1 (V3-T2, owner 2026-11-29). The EXISTING gate functions run on the call prefix after every generated turn; a turn
fails only on issues that were not already present before it (set difference on the prefix). No new gate logic: the only added checks are
the reference word cap / question-ending rate (agent_turn_function_reference_v1) and the caller drift check (owner item 4: the caller's
vehicle model and IDs must match its own world facts)."""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


@lru_cache(maxsize=1)
def reference() -> dict:
    """word cap = p90 of the most common agent turn function (multi_part); question rate = n-weighted q_end over all functions."""
    f = json.loads((ROOT / "registries/linguistic/agent_turn_function_reference_v1.json").read_text())["functions"]
    n = sum(v["n"] for v in f.values())
    top = max(f.values(), key=lambda v: v["n"])
    return {"word_cap": int(top["p90_words"]), "q_rate": round(sum(v["n"] * v["q_end"] for v in f.values()) / n, 3), "min_turns": 4,
            "source": "agent-turn-function-reference/1"}


def _dicts(events) -> list[dict]:
    return [e if isinstance(e, dict) else e.model_dump() for e in events]


def agent_gate_issues(events: list[dict], state: dict, prompt: str, language: str, private_terms: list[str], persona: str | None) -> dict[str, list[str]]:
    from zen.engine import tool_integrity as T
    from zen.engine.v2_gates import language_issues, script_issues
    from zen.registries.domain import load_tools
    tr = {"events": events}
    g = {"tool_schema": T.schema_issues(events, load_tools("automotive")) + T.duplicate_issues(events) + T.idempotency_issues(events)
                        + T.retry_key_issues(events),
         "arg_agreement": T.agreement_issues(events, state, prompt) + T.agreed_arg_issues(events),
         "claimed_success": T.claimed_success_issues(events),
         "result_fidelity": T.fidelity_issues(events) + T.field_issues(events) + T.unavailability_issues(events) + T.outcome_issues(events),
         "eta": T.eta_issues(events),
         "leaks": T.private_leak_issues(events, private_terms) + T.name_issues(events, state, persona, prompt),
         "script": script_issues(tr, language), "language": language_issues(tr, language),
         "turn_order": T.order_issues(events)}
    return {k: v for k, v in g.items() if v}


def rate_issues(agent_texts: list[str]) -> list[str]:
    """the newest agent turn against the reference: word cap, and the running question-ending share (after min_turns)."""
    ref = reference(); out = []
    t = agent_texts[-1].strip(); w = len(t.split())
    if w > ref["word_cap"]:
        out.append(f"the turn has {w} words; keep it to at most {ref['word_cap']} (one point per turn)")
    q = [x.strip().endswith("?") for x in agent_texts if x.strip()]
    if t.endswith("?") and len(q) >= ref["min_turns"] and sum(q) / len(q) > ref["q_rate"]:
        out.append(f"too many of your turns end in a question ({sum(q)}/{len(q)}); this turn should not end with a question")
    return out


def new_issues(before: dict[str, list[str]], after: dict[str, list[str]]) -> dict[str, list[str]]:
    out = {}
    for k, v in after.items():
        n = [x for x in v if x not in set(before.get(k) or [])]
        if n: out[k] = n
    return out


ID = re.compile(r"\b[A-Z]{2,6}[-\s]?\d{3,}\b")


def caller_drift(utt: str, view_text: str, cars: list[str]) -> list[str]:
    """the caller's statements match its world facts: a car model it names must be in its view; an ID it says must be in its view."""
    out = []; v = view_text.lower(); vc = re.sub(r"[\s-]", "", view_text.upper())
    for c in cars:
        if re.search(rf"\b{re.escape(c)}\b", utt, re.I) and c.lower() not in v:
            out.append(f"you mentioned a {c}, but your car is the one in your situation")
    for m in ID.findall(utt or ""):
        if re.sub(r"[\s-]", "", m.upper()) not in vc:
            out.append(f"you said '{m}', which is not one of your own numbers; use the numbers from your situation")
    return out
