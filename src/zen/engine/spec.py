"""Versioned dataset specification (YAML/JSON). The user states WHAT dataset; the engine decides HOW."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, model_validator

SPEC_VERSION = "zen-dataset-spec/1"


class EvalTarget(BaseModel):
    sub_axis: str                       # Zen sub-axis id, e.g. A07.S03 (variants are never scoring targets)
    min_validated: int = 1              # independent parent calls with a verified opportunity
    per_language: bool = False          # require min_validated in every requested language


class Budget(BaseModel):
    max_tokens: int                     # provider-reported input+output tokens, all stages
    max_usd: float | None = None        # enforced only when the provider profile has pricing
    max_calls_accepted: int = 100
    max_attempts: int = 150


class DatasetSpec(BaseModel):
    spec_version: str = SPEC_VERSION
    name: str
    industry: str = "automotive"     # the domain package (zen.domains.<industry>); name kept for compatibility
    scenarios: list[str] | Literal["all"] = "all"           # executable archetype ids
    languages: dict[str, float]                             # language -> weight
    mode_shares: dict[Literal["naturalistic", "diagnostic"], float] = Field(default_factory=lambda: {"naturalistic": 0.6, "diagnostic": 0.4})
    matched_multilingual: bool = False
    business: dict[str, int] = Field(default_factory=lambda: {"min_calls_per_scenario": 1, "min_distinct_outcomes_per_scenario": 1})
    evaluation: list[EvalTarget] = Field(default_factory=list)
    quality: dict[str, float] = Field(default_factory=lambda: {"max_logic_defect_rate": 0.2})
    author: dict[str, str] = Field(default_factory=lambda: {"profile": "claude-generator", "mode": "tool_assisted"})
    reviewer: dict[str, str] = Field(default_factory=lambda: {"profile": "judge-claude"})
    retry: dict[str, int] = Field(default_factory=lambda: {"max_generation_attempts_per_config": 2, "max_repairs": 0})
    concurrency: int = 4
    round_size: int = 4                                     # configs planned per adaptive round
    budget: Budget
    exploration: float = 0.15                               # share of picks reserved for under-sampled configurations
    # allocation diversity (2026-11-19, all configurable; no universal quota):
    #   diminishing_returns  d: business and evaluation terms of a scenario are divided by (1 + calls_so_far)^d
    #   stall_attempted_after n: a catalogue scenario attempted but never realised in n calls stops attracting
    #                          allocation (deficit stays open, reported as a possible realisation-rule/domain conflict)
    #   max_scenario_share   s: optional cap on one scenario's share of accepted calls (None = no cap)
    allocation: dict[str, float | None] = Field(default_factory=lambda: {"diminishing_returns": 0.5, "stall_attempted_after": 3, "max_scenario_share": None})
    seed: int = 2026
    outputs: list[str] = Field(default_factory=lambda: ["jsonl", "checkpoints", "markdown", "spoken_html", "coverage", "cost"])

    @model_validator(mode="after")
    def _check(self):
        if abs(sum(self.languages.values()) - 1) > 1e-6 or abs(sum(self.mode_shares.values()) - 1) > 1e-6:
            raise ValueError("languages and mode_shares weights must each sum to 1")
        if self.author.get("mode") not in ("single", "tool_assisted"):
            raise ValueError("author.mode must be 'single' or 'tool_assisted'")
        return self


def load_spec(path: str) -> DatasetSpec:
    import json
    from pathlib import Path
    import yaml
    t = Path(path).read_text(encoding="utf-8")
    return DatasetSpec.model_validate(yaml.safe_load(t) if path.endswith((".yaml", ".yml")) else json.loads(t))


def validate_spec(spec: DatasetSpec) -> list[str]:
    """Semantic checks against the registries (schema checks happen on load)."""
    from zen.engine.registry import compile_registry
    from zen.registries.languages import load_language
    from zen.registries.taxonomy import load_taxonomy
    probs = []
    try:
        from zen.domains import load
        load(spec.industry)
    except ValueError as e:
        return [str(e)]
    reg = compile_registry(spec.industry)
    if spec.scenarios != "all":
        probs += [f"unknown or non-executable scenario {s}" for s in spec.scenarios if s not in reg["executable"]]
    for l in spec.languages:
        try:
            load_language(l)
        except Exception:
            probs.append(f"unsupported language {l}")
    subs = {s.id for a in load_taxonomy().axes for s in a.sub_axes}
    probs += [f"unknown sub-axis {t.sub_axis} (targets are sub-axes, not variants)" for t in spec.evaluation if t.sub_axis not in subs]
    return probs
