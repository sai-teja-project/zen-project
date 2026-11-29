"""Benchmark / training separation (data contract, 2026-11-20). Architecture only: no training is authorised.

Every situation FAMILY is assigned to exactly one split when it is created (before generation), deterministically from
its family id and a fixed salt, so the assignment cannot drift and cannot be chosen after seeing outcomes:
  benchmark   frozen evaluation items only (checkpoints, hidden assertions, candidate evaluations)
  train       may yield SFT / preference / trajectory records (after the separate supervision gate)
  dev         tuning of generation and evaluation (never reported as benchmark results, never trained on)
A record may only be produced from a family in its own split; leakage checks fail closed."""
from __future__ import annotations

import hashlib
from typing import Iterable

SPLIT_SALT = "zen-splits/1"
SHARES = (("benchmark", 0.5), ("train", 0.4), ("dev", 0.1))
ALLOWED = {"benchmark_item": {"benchmark"}, "candidate_evaluation": {"benchmark"},
           "sft_example": {"train"}, "preference_pair": {"train"}, "trajectory": {"train"},
           "generation_tuning": {"dev"}}


class LeakageError(RuntimeError):
    pass


def split_of(family_id: str, overrides: dict[str, str] | None = None) -> str:
    if overrides and family_id in overrides:
        return overrides[family_id]
    u = int(hashlib.sha256(f"{SPLIT_SALT}|{family_id}".encode()).hexdigest()[:8], 16) / 0xFFFFFFFF
    acc = 0.0
    for name, share in SHARES:
        acc += share
        if u <= acc:
            return name
    return SHARES[-1][0]


def check(records: Iterable[dict], overrides: dict[str, str] | None = None) -> None:
    """Each record: {kind, family_id}. Raises on any record whose family is not in an allowed split for its kind."""
    bad = [(r.get("kind"), r.get("family_id"), split_of(r["family_id"], overrides)) for r in records
           if split_of(r["family_id"], overrides) not in ALLOWED.get(r.get("kind"), set())]
    if bad:
        raise LeakageError(f"{len(bad)} record(s) outside their allowed split, e.g. {bad[:3]}")
