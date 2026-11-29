"""Sampled scenario configuration — everything needed to reproduce a generation request."""
from __future__ import annotations

import hashlib
import json
from typing import Any, Literal

from pydantic import BaseModel, Field


class ScenarioConfig(BaseModel):
    config_id: str = ""
    domain: str
    scenario_id: str  # executable ScenarioDefinition id
    composite_id: str | None = None
    language: str
    mode: Literal["naturalistic", "diagnostic"] = "naturalistic"
    strategy: Literal["independent", "matched_multilingual", "counterfactual"] = "independent"
    family_id: str = ""
    seed: int
    complexity: Literal["simple", "moderate", "messy", "unspecified"] = "moderate"
    business: dict[str, Any] = Field(default_factory=dict)
    customer: dict[str, Any] = Field(default_factory=dict)
    environment: dict[str, Any] = Field(default_factory=dict)
    business_system: dict[str, Any] = Field(default_factory=dict)  # fault plan for the sandbox
    call_events: list[str] = Field(default_factory=list)  # cross-cutting catalogue events
    target_variants: list[str] = Field(default_factory=list)  # diagnostic mode only (conceptual guidance)
    target_sub_axes: list[str] = Field(default_factory=list)  # authoritative target sub-axes, resolved by the planner
    target_conditions: dict[str, str] = Field(default_factory=dict)  # variant -> intended realisation condition
    # why this configuration exists: natural_population | coverage_reconfigured | diagnostic_lever | exploration
    # (coverage-conditioned populations are NOT representative of production call frequencies)
    selection: dict[str, Any] = Field(default_factory=dict)
    counterfactual: dict[str, Any] = Field(default_factory=dict)
    generator_profile: str | None = None  # REQUESTED profile only; the effective one is on trace.provenance.effective_generation

    def semantic_key(self) -> dict[str, Any]:
        """Language-independent part of the config (shared by matched multilingual families)."""
        d = self.model_dump(exclude={"config_id", "language", "seed", "generator_profile", "family_id"})
        return d

    def fingerprint(self) -> str:
        return hashlib.sha256(json.dumps(self.model_dump(exclude={"config_id"}), sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]

    def finalize(self) -> "ScenarioConfig":
        if not self.config_id:
            self.config_id = f"CFG-{self.fingerprint()}"
        if not self.family_id:
            fam = hashlib.sha256(json.dumps(self.semantic_key(), sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:10]
            self.family_id = f"FAM-{fam}"
        return self
