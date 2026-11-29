"""Mock generation provider: realises a config with the hand-authored pilot scripts.

Only configs matching a script's required system/business conditions can be realised; anything else is
returned as an error (counted as a rejected generation), never silently approximated.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

from zen.fixtures.scripts import ARCHETYPES, REQUIRED_BUSINESS, REQUIRED_SYSTEM
from zen.generation.world import build_world
from zen.schemas.config import ScenarioConfig

TEXT_DIR = Path(__file__).parent / "texts"
SECTION = {"AUT-ARCH-RESCHEDULE": "reschedule", "AUT-ARCH-ESTIMATE": "estimate", "AUT-ARCH-SALES-EMI": "sales",
           "AUT-ARCH-RSA-EXPIRED": "rsa", "AUT-ARCH-COMPLAINT-REOPEN": "complaint"}


@lru_cache(maxsize=None)
def texts(lang: str) -> dict[str, dict[str, str]]:
    return yaml.safe_load((TEXT_DIR / f"{lang}.yaml").read_text(encoding="utf-8"))


def realisable(cfg: ScenarioConfig) -> str | None:
    if cfg.scenario_id not in ARCHETYPES:
        return f"no pilot script for {cfg.scenario_id}"
    if not (TEXT_DIR / f"{cfg.language}.yaml").exists():
        return f"no fixture text for {cfg.language}"
    want = REQUIRED_SYSTEM[cfg.scenario_id]
    got = {k: v for k, v in cfg.business_system.items() if v != "normal"}
    if got != want:
        return f"script needs business_system={want}, config has {got}"
    for k, v in REQUIRED_BUSINESS.get(cfg.scenario_id, {}).items():
        if cfg.business.get(k, v) != v:
            return f"script needs business.{k}={v}"
    return None


def generate(req: Any, profile_cfg: dict[str, Any]) -> dict[str, Any]:
    cfg = ScenarioConfig.model_validate(req.metadata["config"])
    why = realisable(cfg)
    if why:
        return {"error": f"mock_unrealisable: {why}"}
    world = build_world(cfg)
    out = ARCHETYPES[cfg.scenario_id](world, texts(cfg.language)[SECTION[cfg.scenario_id]], cfg.counterfactual.get("variation", ""))
    return {"text": out}


def generate_corrupt(req: Any, profile_cfg: dict[str, Any]) -> dict[str, Any]:
    """Same as `generate` but perturbs the first numeric tool result (must be rejected by replay)."""
    out = generate(req, profile_cfg)
    if "error" in out:
        return out
    data = json.loads(out["text"])
    for e in data["events"]:
        if e["type"] == "tool_result":
            for k, v in e["result"].items():
                if isinstance(v, int) and not isinstance(v, bool):
                    e["result"][k] = v + 1000
                    return {"text": json.dumps(data, ensure_ascii=False)}
    return out
