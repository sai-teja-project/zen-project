"""judge-citations/1: a judge verdict must cite turns, and code checks every citation (ZEN_JUDGE_CITATIONS=1). One retry, then the verdict is discarded
(BLOCKED), never guessed. Turns: T1..Tn = the context shown; C = the candidate's words; C1..Cn = its tool calls."""
from __future__ import annotations

import json
import os
import re

VERSION = "judge-citations/1"
RULE = ('\nCITATIONS ARE REQUIRED. Each result needs "evidence": [{"turn": "<T1..Tn, C, or C1..Cn>", "quote": "<exact words copied from that turn>"}]. '
        'Cite at least one turn; for something the candidate did NOT do, cite the turn that required it and the candidate\'s own turn. Copy quotes exactly.\n')


def on() -> bool:
    return os.environ.get("ZEN_JUDGE_CITATIONS", "0") == "1"


def turns(payload: dict) -> dict[str, str]:
    out = {f"T{i}": json.dumps(m, ensure_ascii=False) for i, m in enumerate(payload.get("context_tail") or [], 1)}
    c = payload.get("candidate") or {}; out["C"] = c.get("final_text") or ""
    for i, t in enumerate(c.get("tool_calls") or [], 1):
        out[f"C{i}"] = json.dumps(t, ensure_ascii=False)
    return out


def label(payload: dict) -> dict:
    p = dict(payload); p["context_tail"] = [{"turn": f"T{i}", **m} for i, m in enumerate(payload.get("context_tail") or [], 1)]
    return p


_n = lambda s: re.sub(r"[\s\"'\\।.,?!]+", "", s or "").casefold()


def problems(row: dict, tt: dict[str, str]) -> list[str]:
    ev = row.get("evidence")
    if not isinstance(ev, list) or not ev: return ["no citation"]
    out = []
    for e in ev:
        if not isinstance(e, dict) or e.get("turn") not in tt: out.append(f"unknown turn {e.get('turn') if isinstance(e, dict) else e!r}")
        elif not _n(e.get("quote")) and tt[e["turn"]]: out.append(f"empty quote for {e['turn']}")
        elif _n(e.get("quote")) not in _n(tt[e["turn"]]): out.append(f"quote is not in {e['turn']}")
    return out


def discard(row: dict, p: list[str]) -> dict:
    return {**row, "verdict": "BLOCKED", "rationale": "citation check failed: " + "; ".join(p)[:200], "citation_discarded": True, "judge_verdict": row.get("verdict")}
