"""meta-ledger/1: the coverage ledger over (sub-axis, variant, language, difficulty), and difficulty from measurable settings.

Four separate counters per cell: designed (compiled checkpoint), realised (seen in a generated call), qualified (verified discovery
in an accepted call) and discriminative (separates models). Coverage is credited ONLY from `qualified` (never from intent);
`designed` steers selection toward the emptiest cells. Selection is code only.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterable

VERSION = "meta-ledger/1"
STAGES = ("designed", "realised", "qualified", "discriminative")


def cell(sub_axis: str, variant: str | None, language: str, difficulty: str) -> str:
    return f"{sub_axis}|{variant or '*'}|{language}|{difficulty}"


class CoverageLedger:
    def __init__(self, cells: dict[str, dict[str, int]] | None = None):
        self.cells = cells or {}

    def count(self, key: str, stage: str = "designed") -> int:
        return (self.cells.get(key) or {}).get(stage, 0)

    def add(self, key: str, stage: str = "designed", n: int = 1) -> None:
        if stage not in STAGES: raise ValueError(stage)
        self.cells.setdefault(key, {s: 0 for s in STAGES})[stage] += n

    def priority(self, sub_axis: str, language: str, difficulty: str, variant: str | None = None) -> tuple:
        """lower = emptier = preferred: qualified first, then designed."""
        k = cell(sub_axis, variant, language, difficulty)
        return (self.count(k, "qualified"), self.count(k, "designed"), sub_axis)

    def by_sub_axis(self, stage: str = "designed") -> dict[str, int]:
        out: dict[str, int] = {}
        for k, v in self.cells.items(): out[k.split("|")[0]] = out.get(k.split("|")[0], 0) + v.get(stage, 0)
        return out

    def save(self, p: Path) -> None:
        p.write_text(json.dumps({"version": VERSION, "cells": self.cells}, indent=1, sort_keys=True))

    @classmethod
    def load(cls, p: Path) -> "CoverageLedger":
        return cls(json.loads(p.read_text())["cells"]) if p.exists() else cls()


# ---- difficulty (hypothesis until calibrated by model pass rates) -----------------------------------------------------------------
DIFFICULTY_VERSION = "meta-difficulty/2 (uncalibrated hypothesis)"
# /2 (owner 2026-12-01: all 12 mock CallInfos were "hard" under /1): recall distance enters as a bucket, not raw steps (raw 6-14 steps
# dominated every score); chain length counts EXTRA scenarios (a single scenario adds 0).
WEIGHTS = {"chain_length": 1.0, "plants": 1.0, "ambiguity": 1.0, "recall_distance": 0.5, "tool_faults": 1.0, "language_mixing": 0.5}
THRESHOLDS = (2.0, 4.0)                     # < 2 easy, < 4 medium, else hard
LEVELS = ("easy", "medium", "hard")
PLANTS_FOR = {"easy": 0, "medium": 1, "hard": 2}   # plant budget per target level (the ledger picks the emptiest level)


def recall_bucket(steps: int) -> int:
    return 0 if steps < 2 else 1 if steps <= 4 else 2


def score_inputs(settings: dict[str, float]) -> dict[str, float]:
    s = dict(settings)
    s["chain_length"] = max(0, int(s.get("chain_length", 1)) - 1)
    s["recall_distance"] = recall_bucket(int(s.get("recall_distance", 0)))
    return s


def difficulty(settings: dict[str, float]) -> dict[str, Any]:
    si = score_inputs(settings)
    score = sum(WEIGHTS[k] * float(si.get(k, 0)) for k in WEIGHTS)
    level = "easy" if score < THRESHOLDS[0] else "medium" if score < THRESHOLDS[1] else "hard"
    return {"level": level, "score": round(score, 2), "settings": settings, "score_inputs": si, "version": DIFFICULTY_VERSION, "calibrated": False}


def target_level(ledger: "CoverageLedger", language: str) -> str:
    """the difficulty level with the fewest designed checkpoints for this language (ties: easy first)."""
    tot = {l: sum(v.get("designed", 0) for k, v in ledger.cells.items() if k.split("|")[2] == language and k.split("|")[3] == l) for l in LEVELS}
    return min(LEVELS, key=lambda l: (tot[l], LEVELS.index(l)))
