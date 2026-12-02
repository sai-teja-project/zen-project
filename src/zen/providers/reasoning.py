"""Per-role reasoning budgets (reasoning-budget/1, 2026-11-24). Profile key:
  reasoning_budget: {<role>: off|low|medium|high}      # role = providers.costs.role_of(stage); absent = provider default
  reasoning_off: between_tools|disabled                # Anthropic only, REQUIRED for "off": Sonnet 5.5 takes between_tools,
                                                       # Sonnet 5 takes disabled; the served version is not verifiable here
Active only with ZEN_REASONING_BUDGET=1 (default off = unchanged request bodies). Wire shapes are from provider docs and
have NOT been tried against the proxy."""
from __future__ import annotations

import os
from typing import Any

LEVELS = ("off", "low", "medium", "high")


def budget_for(cfg: dict[str, Any], stage: str) -> str | None:
    if os.environ.get("ZEN_REASONING_BUDGET", "0") != "1" and not cfg.get("reasoning_always"):   # screening profiles opt in alone
        return None
    from zen.providers.costs import role_of
    v = (cfg.get("reasoning_budget") or {}).get(role_of(stage))
    if v is False:                       # YAML 1.1 reads a bare `off` as false
        v = "off"
    if v is not None and v not in LEVELS:
        raise ValueError(f"reasoning budget {v!r} not in {LEVELS}")
    return v


def anthropic(body: dict[str, Any], cfg: dict[str, Any], stage: str) -> None:
    b = budget_for(cfg, stage)
    if b is None:
        return
    if b == "off":
        off = cfg.get("reasoning_off")
        if off not in ("between_tools", "disabled"):
            from zen.providers.base import ProviderConfigError
            raise ProviderConfigError("reasoning 'off' on Anthropic needs reasoning_off: between_tools | disabled in the profile")
        body["thinking"] = {"type": off}
    else:
        body["output_config"] = {**body.get("output_config", {}), "effort": b}


def openai_compat(body: dict[str, Any], cfg: dict[str, Any], stage: str) -> None:
    b = budget_for(cfg, stage)
    if b is not None:
        body["reasoning_effort"] = "none" if b == "off" else b


def gemini(gen: dict[str, Any], cfg: dict[str, Any], stage: str) -> None:
    b = budget_for(cfg, stage)
    if b is not None:                    # Gemini 3 has no true "off": minimal is the lowest level
        gen["thinkingConfig"] = {"thinkingLevel": "minimal" if b == "off" else b}
