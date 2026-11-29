"""Deterministic taxonomy-id resolution for ADVISORY metadata (author labels). Never decides applicability or coverage.

resolve("A04.S01")     -> sub-axis, kept
resolve("A04.S01.V07") -> known variant, resolved to its parent sub-axis A04.S01 (logged)
resolve("A99.S9")      -> unknown, dropped (logged); never silently accepted
"""
from __future__ import annotations

from functools import lru_cache


@lru_cache(maxsize=1)
def _ids() -> tuple[frozenset[str], dict[str, str]]:
    from zen.registries.taxonomy import load_taxonomy
    tax = load_taxonomy()
    subs = frozenset(s.id for a in tax.axes for s in a.sub_axes)
    parent = {v.id: ".".join(v.id.split(".")[:2]) for v in tax.variants()}
    return subs, parent


def resolve(i: str) -> dict[str, str | None]:
    subs, parent = _ids()
    if i in subs:
        return {"original": i, "resolved": i, "action": "kept_sub_axis"}
    if i in parent and parent[i] in subs:
        return {"original": i, "resolved": parent[i], "action": "variant_resolved_to_parent_sub_axis"}
    return {"original": i, "resolved": None, "action": "unknown_id_dropped"}


def sub_axis_of(variant_or_sub_axis: str) -> str | None:
    return resolve(variant_or_sub_axis)["resolved"]
