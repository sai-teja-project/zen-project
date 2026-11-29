"""Pilot configuration set: 5 archetypes x 6 languages as matched multilingual families,
plus a diagnostic counterfactual family (clean vs negation-lost STT) for rescheduling."""
from __future__ import annotations

from zen.fixtures.scripts import REQUIRED_BUSINESS, REQUIRED_SYSTEM
from zen.registries.domain import load_scenarios
from zen.sampling.sampler import Sampler
from zen.schemas.config import ScenarioConfig

LANGS = ["hi-IN", "ta-IN", "te-IN", "kn-IN", "ml-IN", "mr-IN"]

CONDITIONS = {
    "AUT-ARCH-RESCHEDULE": dict(customer={"decision_confidence": "undecided", "needs_to_consult": "spouse", "time_pressure": "low", "emotional_state": "calm"},
                                environment={"setting": "family_conversation", "noise": "intermittent", "line_quality": "good"}),
    "AUT-ARCH-ESTIMATE": dict(customer={"time_pressure": "high", "interruption_tendency": "high", "misconception": "believes_estimate_final", "budget_sensitivity": "high"},
                              environment={"setting": "busy_marketplace", "noise": "persistent", "line_quality": "good"}),
    "AUT-ARCH-SALES-EMI": dict(customer={"domain_knowledge": "medium", "misconception": "expects_corporate_discount", "talkativeness": "low"},
                               environment={"setting": "office", "noise": "none", "line_quality": "good"}),
    "AUT-ARCH-RSA-EXPIRED": dict(customer={"emotional_state": "anxious", "time_pressure": "high"},
                                 environment={"setting": "roadside_traffic", "noise": "persistent", "line_quality": "intermittent"}),
    "AUT-ARCH-COMPLAINT-REOPEN": dict(customer={"emotional_state": "angry", "wants_human": "yes", "interruption_tendency": "high"},
                                      environment={"setting": "office", "noise": "none", "line_quality": "good"}),
}


def base_config(sid: str, seed: int) -> ScenarioConfig:
    sd = load_scenarios("automotive")[sid]
    c = CONDITIONS[sid]
    return ScenarioConfig(domain="automotive", scenario_id=sid, composite_id=sd.composite, language="hi-IN", seed=seed,
                          mode="naturalistic", complexity="messy", customer=dict(c["customer"]), environment=dict(c["environment"]),
                          business=dict(REQUIRED_BUSINESS.get(sid, {})),
                          business_system={t: "normal" for t in sd.condition_space.business_system} | REQUIRED_SYSTEM[sid],
                          generator_profile="mock-generator")


def pilot_configs(seed: int = 2026) -> list[ScenarioConfig]:
    out: list[ScenarioConfig] = []
    for i, sid in enumerate(CONDITIONS):
        out += Sampler.matched_multilingual(base_config(sid, seed + i), LANGS, seed + 100 + i)
    for lang in ("hi-IN", "ta-IN"):
        base = base_config("AUT-ARCH-RESCHEDULE", seed)
        base.language = lang
        fam = Sampler.counterfactual(base, {"clean_stt": {}, "negation_lost": {}})
        out += fam
    return out
