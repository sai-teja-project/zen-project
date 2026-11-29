"""Domain registry schemas.

Two layers, maintained independently:
* `DomainCatalog` — the source classification (use cases, scenarios, composite calls, transitions,
  cross-cutting events, call shapes), imported verbatim from the supplied catalogue.
* `ScenarioDefinition` — an executable workflow spec (policies, tools, state, terminal states)
  for the sandbox. Business policies we had to invent are flagged `synthetic: true`.
"""
from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

Direction = Literal["inbound", "outbound"]


class CatalogScenario(BaseModel):
    id: str
    stage: str
    name: str
    direction: Direction


class CatalogUseCase(BaseModel):
    id: str
    name: str
    meta: str = ""
    scenarios: list[CatalogScenario] = Field(default_factory=list)


class Composite(BaseModel):
    id: str
    flow: str
    scenarios: list[str]
    use_cases: list[str]
    direction: Direction
    also_on_call: list[str] = Field(default_factory=list)


class Transition(BaseModel):
    from_scenario: str
    to_scenario: str
    reason: str
    used_in_composite: bool = False


class CallEvent(BaseModel):
    id: str
    name: str
    description: str


class CallShape(BaseModel):
    id: str
    name: str
    example: str


class DomainCatalog(BaseModel):
    domain: str
    version: str
    source: str
    source_sha256: str
    use_cases: list[CatalogUseCase]
    composites: list[Composite]
    transitions: list[Transition]
    call_events: list[CallEvent]
    call_shapes: list[CallShape]
    notes: list[str] = Field(default_factory=list)

    def scenario(self, sid: str) -> CatalogScenario:
        for u in self.use_cases:
            for s in u.scenarios:
                if s.id == sid:
                    return s
        raise KeyError(sid)

    def scenario_ids(self) -> set[str]:
        return {s.id for u in self.use_cases for s in u.scenarios}

    def composite(self, cid: str) -> Composite:
        for c in self.composites:
            if c.id == cid:
                return c
        raise KeyError(cid)

    def allowed_moves(self) -> set[tuple[str, str]]:
        return {(t.from_scenario, t.to_scenario) for t in self.transitions}


class Policy(BaseModel):
    id: str
    text: str
    kind: Literal["sop", "conditional", "prerequisite", "privacy", "escalation", "disclosure"] = "sop"
    synthetic: bool = True  # True = invented for the sandbox, not from a source SOP


class ToolParam(BaseModel):
    type: Literal["string", "integer", "number", "boolean", "array", "object"]
    description: str = ""
    enum: list[Any] | None = None
    items: dict[str, Any] | None = None


class ToolSpec(BaseModel):
    name: str
    description: str
    mutating: bool = False
    requires_confirmation: bool = False
    idempotency_key_param: str | None = None
    parameters: dict[str, ToolParam] = Field(default_factory=dict)
    required: list[str] = Field(default_factory=list)
    returns: dict[str, Any] = Field(default_factory=dict)
    depends_on: list[str] = Field(default_factory=list)

    def json_schema(self) -> dict[str, Any]:
        props = {k: {kk: vv for kk, vv in p.model_dump().items() if vv not in (None, "")} for k, p in self.parameters.items()}
        return {
            "name": self.name,
            "description": self.description,
            "parameters": {"type": "object", "properties": props, "required": self.required},
        }


class ConditionSpace(BaseModel):
    """Per-scenario sampling space: dimension -> allowed values (optionally weighted)."""

    business: dict[str, list[Any]] = Field(default_factory=dict)
    customer: dict[str, list[Any]] = Field(default_factory=dict)
    environment: dict[str, list[Any]] = Field(default_factory=dict)
    business_system: dict[str, list[Any]] = Field(default_factory=dict)


class ScenarioDefinition(BaseModel):
    id: str  # archetype id, e.g. AUT-ARCH-RESCHEDULE
    title: str
    catalog_scenarios: list[str]
    composite: str | None = None
    use_cases: list[str]
    direction: Direction
    customer_objective: str
    secondary_objectives: list[str] = Field(default_factory=list)
    entities: list[str] = Field(default_factory=list)
    required_information: list[str] = Field(default_factory=list)
    persona: str
    workflow: list[str]
    policies: list[Policy]
    tools: list[str]
    escalation_conditions: list[str] = Field(default_factory=list)
    terminal_states: list[str]
    state_transitions: list[str] = Field(default_factory=list)
    initial_state: dict[str, Any]
    condition_space: ConditionSpace = Field(default_factory=ConditionSpace)
    opportunity_hints: list[str] = Field(default_factory=list)  # variant IDs this scenario can expose
    # Alternative, internally consistent business states (2026-11-18): {id, description, set: {dotted.path: value}}.
    # Sampled per call so independent calls do not share one world; matched families may pin one.
    world_variants: list[dict[str, Any]] = Field(default_factory=list)
    # Speaker-perspective context (2026-11-18): why the business calls (outbound) and the customer's own, ordinary,
    # private reason (one sampled per call). customer_objective stays as the test designer's summary, not shown as a goal.
    business_purpose: str | None = None
    customer_reasons: list[str] = Field(default_factory=list)
    synthetic_notes: list[str] = Field(default_factory=list)
    grounding: dict[str, Any] = Field(default_factory=dict)  # provenance when compiled by zen.domain.grounding
    # Logical composition contract (2026-11-19, zen.domain.composition). None = legacy implicit conjunction of
    # catalog_scenarios in listed order, reported as UNCONFIRMED. Keys: required, optional, conditional [{scenario, when}],
    # alternatives [[branch ids], ...] (exactly one branch per call), sequence [[a, b]], terminal_outcomes, provenance.
    composition: dict[str, Any] | None = None
