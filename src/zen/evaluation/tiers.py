"""v2-tiers/1: which sub-axes a v2 score may use (registries/evaluation/v2_tiers.yaml).
Headline = validated sub-axes only. Provisional sub-axes get their own table with the KAT pass rate next to each score and
never enter the headline. 'out' sub-axes are not scored. A sub-axis in none of the lists is treated as out."""
from __future__ import annotations

from functools import lru_cache
from typing import Any

import yaml


@lru_cache(maxsize=1)
def tiers() -> dict[str, Any]:
    from zen.paths import PROMPTS
    return yaml.safe_load((PROMPTS.parent / "registries/evaluation/v2_tiers.yaml").read_text())


def tier_of(sid: str) -> str:
    t = tiers()
    return "validated" if sid in (t.get("validated") or {}) else "provisional" if sid in (t.get("provisional") or {}) else "out"


def kat(sid: str) -> dict[str, Any] | None:
    t = tiers()
    return (t.get("validated") or {}).get(sid) or (t.get("provisional") or {}).get(sid)
