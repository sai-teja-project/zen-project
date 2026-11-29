"""Independent semantic critic (completed-trace review), §30-31 of the 2026-11-17 brief.

The generator is not the judge of its own output: the critic runs as a separate inference (any provider profile,
incl. the file handoff used for prompt-only subagents) on the finished call plus the deterministic findings.
Findings are advisory until calibrated against team reviews (registries/feedback); they are stored, never applied
silently. Critic false positives/negatives are measured through the same feedback store.
"""
from __future__ import annotations

import json
from typing import Any

from pydantic import BaseModel, Field

from zen.export.review import trace_markdown
from zen.generation.world import World
from zen.paths import PROMPTS
from zen.schemas.trace import Trace

import os

CRITIC_VERSION = os.environ.get("ZEN_CRITIC_VERSION", "semantic_validation/critic_v2")
CATEGORIES = {"agent_knowledge_leak", "customer_knowledge_leak", "authorization", "constraint_violation", "ungrounded_claim",
              "unanswered_question", "policy", "outcome_mislabel", "voice_event_causality", "implausible_stt_error",
              "realism", "other"}


class CriticFinding(BaseModel):
    trace_id: str = ""
    event_ids: list[str] = Field(default_factory=list)
    category: str = "other"
    severity: str = "uncertain"
    evidence: str = ""
    explanation: str = ""
    certainty: str = "uncertain"
    invalidates: str = "none"
    prevention: str = ""


class CriticReport(BaseModel):
    trace_id: str
    critic_version: str = CRITIC_VERSION
    reviewer: str = ""
    findings: list[CriticFinding] = Field(default_factory=list)
    realism: dict[str, Any] = Field(default_factory=dict)
    scores: dict[str, Any] = Field(default_factory=dict)
    manufactured_signals: list[str] = Field(default_factory=list)


def build_prompt(t: Trace, world: World, deterministic: dict) -> str:
    sd = world.scenario
    pol = "\n".join(f"- {p.id} ({p.kind}): {p.text}" for p in sd.policies)
    brief = {"objective": sd.customer_objective, **world.cfg.customer}
    det = [f"{x['code']} at {x.get('event_id')}: {x['message'][:160]}" for x in deterministic.get("errors", []) + deterministic.get("warnings", [])
           if x["code"] not in ("variant_name_resolved", "unknown_variant_dropped")]
    body = (PROMPTS / (CRITIC_VERSION + ".md")).read_text(encoding="utf-8")
    subs = {"policies": pol or "(none)", "customer_brief": json.dumps(brief, ensure_ascii=False),
            "agent_prompt": world.agent_system_prompt[:2500], "deterministic": "\n".join(det) or "(no findings)",
            "call": trace_markdown(t)}
    for k, v in subs.items():
        body = body.replace("{{" + k + "}}", v)
    return body


def parse(text: str, trace_id: str, reviewer: str) -> CriticReport:
    from zen.generation.generator import extract_json
    data = extract_json(text)
    fs = []
    for f in data.get("findings", []):
        f = {k: v for k, v in f.items() if k in CriticFinding.model_fields}
        if f.get("category") not in CATEGORIES:
            f["category"] = "other"
        fs.append(CriticFinding(trace_id=trace_id, **f))
    return CriticReport(trace_id=trace_id, reviewer=reviewer, findings=fs, realism=data.get("realism", {}),
                        scores=data.get("scores", {}), manufactured_signals=data.get("manufactured_signals", []))
