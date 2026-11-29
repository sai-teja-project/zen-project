"""Cost ledger v2 (ledger/2, 2026-11-24): role mapping and aggregation. Reads v1 rows unchanged (missing fields derived)."""
from __future__ import annotations

import collections
import json
import os
import re
from pathlib import Path
from typing import Any, Iterable

LEDGER_VERSION = "ledger/2"
INR_PER_USD = 100.0            # planning rate (owner decision 2026-11-24)
INR_PER_USD_ALT = 93.51        # experiments/economics/assumptions.yaml, 2026-11-19
ROLE = {"situation_synthesis": "situation", "whole_call_author": "author", "single_author": "author",
        "agent_turn": "agent", "customer_turn": "customer", "customer_listen": "customer", "customer_realize": "customer",
        "customer_single": "customer", "recognition_realisation": "channel", "director": "director",
        "agent_view_verification": "agent_view", "logic_review": "logic_review", "discovery": "discovery",
        "discovery_completion": "completion", "mutation_generation": "mutation", "mutation_distractors": "mutation", "mutation_valid": "valid_variants", "judge": "judge", "kat_verify": "judge", "turn_repair": "repair",
        "assertion_repair": "repair", "golden_annotation": "golden", "golden_review": "golden_review", "candidate": "candidate"}
TOK = ("input_tokens", "cached_tokens", "cache_write_tokens", "output_tokens", "reasoning_tokens")


def role_of(stage: str) -> str:
    return ROLE.get(stage, stage or "unspecified")


def served_model(row: dict[str, Any]) -> str | None:
    """What actually served the request, as far as the route exposes it."""
    i = row.get("identity") or {}
    return row.get("served_model") or i.get("api_model_path") or (f"deployment:{i['deployment_id']}" if i.get("deployment_id") else None)


def inr_rate() -> float:
    return float(os.environ.get("ZEN_INR_PER_USD", INR_PER_USD))


def rows(*paths: str | Path) -> list[dict[str, Any]]:
    """Ledger rows from files or run folders (every api_ledger.jsonl below a folder)."""
    out = []
    for p in map(Path, paths):
        for f in ([p] if p.is_file() else sorted(p.rglob("api_ledger.jsonl"))):
            for l in f.read_text(encoding="utf-8").splitlines():
                if l.strip():
                    out.append(json.loads(l))
    return out


_TRACE = re.compile(r"(S(?:YN|IT)-[A-Z0-9]+(?:-\d+)?(?:-[A-Z]+)?(?=__|-[ABCW]\b|-[ABCW]-|\||$)|SYN-[0-9A-F]{8}|SIM-[0-9a-f]{16})")


def trace_of(row: dict[str, Any]) -> str | None:
    if row.get("trace"):
        return row["trace"]
    ref = row.get("ref") or ""
    m = re.search(r"/(S[A-Z]+-[A-Z0-9-]+?)__[A-Z]__a\d+", ref) or re.search(r"(SYN-[0-9A-F]{8}(?:-L)?)", ref) or _TRACE.search(ref)
    return m.group(1) if m else None


def item_of(row: dict[str, Any]) -> str | None:
    if row.get("item"):
        return row["item"]
    m = re.search(r"(SIM-[0-9a-f]{16}-(?:OPP-[0-9a-f]+|CP\d+))", row.get("ref") or "")
    return m.group(1) if m else None


def _add(c: collections.Counter, r: dict[str, Any]) -> None:
    c["requests"] += 1
    for k in TOK:
        c[k] += r.get(k) or 0
    c["retries"] += (r.get("attempt") or 0) > 0
    c["errors"] += bool(r.get("error")); c["batch"] += bool(r.get("batch")); c["cost_unknown"] += bool(r.get("cost_unknown"))
    c["usd"] += r.get("cost_usd") or 0.0


def aggregate(rs: Iterable[dict[str, Any]], *keys: str) -> dict[tuple, dict[str, Any]]:
    """Group by any of: stage, role, profile, model, served, trace, item. Requests without a trace ref (recognition,
    logic review) inherit the trace of the preceding request in the same ledger (calls run sequentially)."""
    out: dict[tuple, collections.Counter] = {}
    last = None
    for r in rs:
        t = trace_of(r)
        if t:
            last = t
        v = {"stage": r.get("stage"), "role": role_of(r.get("stage", "")), "profile": r.get("profile"), "model": r.get("model"),
             "served": served_model(r), "trace": t or last, "item": item_of(r)}
        _add(out.setdefault(tuple(v[k] for k in keys), collections.Counter()), r)
    return {k: {**{x: c[x] for x in ("requests", *TOK, "retries", "errors", "batch", "cost_unknown")}, "usd": round(c["usd"], 6),
                "inr": round(c["usd"] * inr_rate(), 4)} for k, c in out.items()}
