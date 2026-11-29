"""Opportunity contracts (registries/evaluation/opportunity_contracts.yaml): prospective levers, retrospective
required/alternative behaviour, scopes, scoring and support status per Zen sub-axis."""
from __future__ import annotations

from functools import lru_cache
from typing import Any

import yaml

from zen.paths import PROMPTS


def version() -> str:
    import os
    v = os.environ.get("ZEN_EVAL_CONTRACTS", "1")
    if v not in ("1", "2"):
        raise ValueError(f"unknown ZEN_EVAL_CONTRACTS {v!r}")
    return v


@lru_cache(maxsize=2)
def _contracts(v: str) -> dict[str, Any]:
    d = PROMPTS.parent / "registries/evaluation"
    c = yaml.safe_load((d / "opportunity_contracts.yaml").read_text(encoding="utf-8"))["contracts"]
    if v == "2":
        for sid, o in yaml.safe_load((d / "opportunity_contracts_v2.yaml").read_text(encoding="utf-8"))["contracts"].items():
            if sid not in c:
                raise ValueError(f"overlay names an unknown sub-axis {sid}")
            c[sid] = {**c[sid], **o}
    return c


def contracts() -> dict[str, Any]:
    return _contracts(version())


def levers(sub_axis: str) -> list[str]:
    return list((contracts().get(sub_axis) or {}).get("levers") or [])


def brief(sub_axis: str) -> str:
    c = contracts().get(sub_axis) or {}
    if not c or c.get("status", "").startswith(("no_rubric", "unsupported")):
        return ""
    return (f"observable when: {c.get('observable_when')}; required: {c.get('required')}; legitimate alternatives: "
            f"{'; '.join(c.get('alternatives') or [])}; NOT applicable: {'; '.join(c.get('not_applicable') or []) or '-'}")
