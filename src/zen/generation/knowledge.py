"""Render the behaviour knowledge layer for the generation prompt (compact, provenance shown)."""
from __future__ import annotations

from functools import lru_cache

import yaml

from zen.paths import PROMPTS

PATH = PROMPTS.parent / "registries" / "knowledge" / "conversation_behaviour.yaml"
TAG = {"real_calls_aggregate": "real calls", "linguistic": "linguistics", "annotator_corpus": "native annotators",
       "synthetic_hypothesis": "hypothesis", "unverified": "unverified"}


@lru_cache(maxsize=1)
def load() -> dict:
    return yaml.safe_load(PATH.read_text(encoding="utf-8"))


def render(mode: str | None = None) -> str:
    """Principles for the given generation mode only (phenomenon principles are diagnostic-only since 1.1)."""
    out = []
    for group, items in load()["principles"].items():
        items = [p for p in items if mode is None or mode in p.get("modes", ["naturalistic", "diagnostic"])]
        if items:
            out.append(f"{group.replace('_', ' ')}:")
            out += [f"- {p['text']} [{TAG.get(p['provenance'], p['provenance'])}]" for p in items]
    return "\n".join(out)


def ids() -> list[str]:
    return [p["id"] for items in load()["principles"].values() for p in items]
