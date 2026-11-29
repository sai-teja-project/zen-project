"""Population tracks, splits and leakage checks.

Split unit = independence cluster: matched multilingual families and counterfactual families stay together, so a
translated or lightly varied twin can never sit in a different split from its source. Assignment is a stable hash
of (cluster, salt): dev / test / reserved. Leakage check: character-trigram Jaccard on customer+agent speech and
structural signature (scenario, tool path, outcome) across splits; exact-text dedup alone is not enough."""
from __future__ import annotations

import hashlib
import re
from itertools import combinations
from typing import Any

TRACKS = ("naturalistic", "diagnostic", "compositional", "matched_multilingual", "counterfactual")


def cluster_of(t) -> str:
    return t.family_id or t.trace_id


def tracks_of(t, cfg=None) -> list[str]:
    out = [t.mode]
    if cfg is not None and getattr(cfg, "strategy", "independent") != "independent":
        out.append("matched_multilingual")
    if cfg is not None and getattr(cfg, "counterfactual", None):
        out.append("counterfactual")
    if len({e.tool_name for e in t.events if e.type == "tool_call"}) >= 2:
        out.append("compositional")
    return out


def split_of(cluster: str, salt: str = "zen-v1", shares=(("dev", 0.4), ("test", 0.4), ("reserved", 0.2))) -> str:
    x = int(hashlib.sha256(f"{salt}:{cluster}".encode()).hexdigest()[:8], 16) / 0xFFFFFFFF
    acc = 0.0
    for name, w in shares:
        acc += w
        if x <= acc:
            return name
    return shares[-1][0]


def _grams(t) -> set[str]:
    s = re.sub(r"\s+", " ", " ".join((e.reference_text or e.raw_text or "") for e in t.events if e.type in ("customer_speech", "agent_generated")))
    return {s[i:i + 3] for i in range(max(0, len(s) - 2))}


def structure(t) -> tuple:
    return (t.scenario_id, tuple(e.tool_name for e in t.events if e.type == "tool_call"), t.terminal_state)


def leakage(traces, split: dict[str, str], lexical_threshold: float = 0.6) -> list[dict[str, Any]]:
    """Pairs in DIFFERENT splits that are lexically near-identical, or same language-independent structure AND same
    cluster (should be impossible by construction; reported if it happens)."""
    g = {t.trace_id: _grams(t) for t in traces}; out = []
    for a, b in combinations(traces, 2):
        if split[a.trace_id] == split[b.trace_id]:
            continue
        A, B = g[a.trace_id], g[b.trace_id]
        j = len(A & B) / max(1, len(A | B))
        if j >= lexical_threshold or (cluster_of(a) == cluster_of(b)):
            out.append({"a": a.trace_id, "b": b.trace_id, "jaccard": round(j, 3), "same_cluster": cluster_of(a) == cluster_of(b),
                        "same_structure": structure(a) == structure(b)})
    return out
