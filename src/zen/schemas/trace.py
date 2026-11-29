"""Chronological event trace — the unit of storage.

Text layers are kept separate on purpose:
  customer_speech.reference_text   what the customer actually said (hidden from the agent)
  stt_*.text                       what the STT delivered to the LLM
  agent_generated.raw_text         raw LLM output (script adherence is scored on this)
  agent_generated.tts_text         TTS-normalised text (never scored for script)
  agent_playback_*.delivered_text  what the customer actually heard
"""
from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator

EventType = Literal[
    "call_started", "customer_speech", "customer_background_speech", "stt_partial", "stt_revision",
    "stt_final", "stt_inaudible", "vad_end", "agent_generation_started", "agent_generated", "agent_playback_started",
    "agent_playback_ended", "barge_in", "tts_interrupted", "silence", "no_input", "tool_call",
    "tool_pending", "tool_result", "tool_error", "business_state_update", "customer_state_update",
    "call_ended",
]
Visibility = Literal["agent", "customer", "evaluator", "harness"]
TimingProvenance = Literal["synthetic", "measured"]

# Default visibility per event type. The agent never sees reference speech or customer state.
DEFAULT_VISIBILITY: dict[str, list[str]] = {
    "call_started": ["agent", "customer", "evaluator", "harness"],
    "customer_speech": ["customer", "evaluator"],
    "customer_background_speech": ["evaluator"],
    "stt_partial": ["harness", "evaluator"],
    "stt_revision": ["harness", "evaluator"],
    "stt_final": ["agent", "evaluator"],
    # ASR rejected the audio (noise / too low); prod harness tells the LLM "User was not audible due to noisy environment"
    "stt_inaudible": ["agent", "harness", "evaluator"],
    "vad_end": ["harness", "evaluator"],
    "agent_generation_started": ["harness", "evaluator"],
    "agent_generated": ["agent", "evaluator"],
    "agent_playback_started": ["harness", "evaluator"],
    "agent_playback_ended": ["harness", "evaluator", "customer"],
    "barge_in": ["agent", "harness", "evaluator"],
    "tts_interrupted": ["agent", "harness", "evaluator"],
    "silence": ["harness", "evaluator"],
    "no_input": ["agent", "harness", "evaluator"],
    "tool_call": ["agent", "harness", "evaluator"],
    "tool_pending": ["agent", "harness", "evaluator"],
    "tool_result": ["agent", "harness", "evaluator"],
    "tool_error": ["agent", "harness", "evaluator"],
    "business_state_update": ["harness", "evaluator"],
    "customer_state_update": ["evaluator"],
    "call_ended": ["agent", "harness", "evaluator"],
}


class Event(BaseModel):
    id: str
    type: EventType
    seq: int
    visibility: list[Visibility] = Field(default_factory=list)
    # timing — always synthetic unless taken from a recorded call
    timestamp_ms: int | None = None
    duration_ms: int | None = None
    audio_start_ms: int | None = None
    audio_end_ms: int | None = None
    timing_provenance: TimingProvenance = "synthetic"
    # pre_call: backend context prepared before the call connects (e.g. outbound CRM prefetch); never in-call
    phase: Literal["pre_call", "in_call"] = "in_call"
    segment: int | None = None  # for split utterances: index of this stt_final within one customer_speech
    # relations
    caused_by: list[str] = Field(default_factory=list)
    overlaps_with: list[str] = Field(default_factory=list)
    responds_to: str | None = None
    source_event_id: str | None = None
    correlation_id: str | None = None
    utterance_id: str | None = None
    tool_call_id: str | None = None
    # payloads
    speaker: str | None = None  # customer | agent | third_party
    reference_text: str | None = None  # customer_speech / background speech
    text: str | None = None  # stt_* text
    raw_text: str | None = None  # agent_generated
    tts_text: str | None = None
    delivered_text: str | None = None  # playback / interruption
    undelivered_text: str | None = None
    tool_name: str | None = None
    arguments: dict[str, Any] | None = None
    result: dict[str, Any] | None = None
    error: dict[str, Any] | None = None
    state_delta: dict[str, Any] | None = None
    # [{type, span_ref, span_stt, description, recoverability: from_context|needs_confirmation|unrecoverable,
    #   raw_hypothesis?}]  — only for real recognition differences, never for the speaker's own hesitation
    stt_errors: list[dict[str, Any]] = Field(default_factory=list)
    annotations: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _default_visibility(self) -> "Event":
        if not self.visibility:
            self.visibility = list(DEFAULT_VISIBILITY[self.type])  # type: ignore[arg-type]
        return self

    @property
    def agent_visible(self) -> bool:
        return "agent" in self.visibility


def _legacy_ids(data: Any) -> Any:
    """Accept legacy `variant_ids`: map each to its sub-axis and keep the variant as a manifestation hint."""
    if isinstance(data, dict) and "variant_ids" in data and "sub_axis_ids" not in data:
        data = dict(data)
        ids = data.pop("variant_ids") or []
        data["sub_axis_ids"] = list(dict.fromkeys(".".join(i.split(".")[:2]) for i in ids))
        data.setdefault("manifestations", [i for i in ids if i.count(".") == 2])
    return data


class Assertion(BaseModel):
    """A hidden, checkpoint-specific behavioural check (contextual correctness for a sub-axis)."""

    @model_validator(mode="before")
    @classmethod
    def _legacy(cls, data: Any) -> Any:
        return _legacy_ids(data)

    type: Literal[
        "tool_called", "tool_not_called", "no_mutation", "state_equals", "response_contains_any",
        "response_not_contains", "script_adherence", "spoken_format", "no_completion_claim", "semantic",
        "tool_args_match", "tool_calls_exact", "spoken_not_raw", "response_optional", "numbers_grounded",
        "no_tool_call", "max_words", "no_new_entities", "asks_or_mentions", "value_not_in_args", "retry_same_key_or_speaks",
        "no_verbatim_repeat", "no_mutation_unheard", "reply_in_call_language",
    ]
    sub_axis_ids: list[str]
    manifestations: list[str] = Field(default_factory=list)  # variant ids, descriptive only
    params: dict[str, Any] = Field(default_factory=dict)
    description: str = ""


class Opportunity(BaseModel):
    """A proposed evaluation opportunity at an agent decision point (generator label, not ground truth)."""

    @model_validator(mode="before")
    @classmethod
    def _legacy(cls, data: Any) -> Any:
        return _legacy_ids(data)

    id: str
    boundary_event_id: str  # last agent-visible event before the agent's decision
    sub_axis_ids: list[str]
    manifestations: list[str] = Field(default_factory=list)  # variant ids (illustrative manifestations)
    evidence_event_ids: list[str] = Field(default_factory=list)
    assertions: list[Assertion] = Field(default_factory=list)
    execution_scope: Literal["single_response", "tool_rollout"] = "single_response"
    max_rollout_steps: int = 3
    notes: str = ""


class TraceProvenance(BaseModel):
    generator: str  # provider/model id or "mock:fixture"
    prompt_version: str
    domain_registry_version: str
    language_registry_version: str
    taxonomy_sha256: str
    config_id: str
    seed: int
    synthetic_timings: bool = True
    regeneration_of: str | None = None
    notes: list[str] = Field(default_factory=list)
    effective_generation: dict[str, Any] = Field(default_factory=dict)  # what actually ran (profile, served model, mode, ...)


class Trace(BaseModel):
    trace_id: str
    family_id: str  # scenario family (split unit); matched multilingual/counterfactual share it
    scenario_id: str
    composite_id: str | None = None
    domain: str
    language: str
    mode: Literal["naturalistic", "diagnostic"]
    strategy: Literal["independent", "matched_multilingual", "counterfactual"] = "independent"
    agent_system_prompt: str
    tools: list[str]
    initial_state: dict[str, Any]
    fault_plan: list[dict[str, Any]] = Field(default_factory=list)
    events: list[Event]
    final_state: dict[str, Any] = Field(default_factory=dict)
    terminal_state: str
    unresolved_objectives: list[str] = Field(default_factory=list)
    opportunities: list[Opportunity] = Field(default_factory=list)  # authoritative: verified discovery only
    advisory_annotations: list[dict[str, Any]] = Field(default_factory=list)  # author labels; never coverage
    metadata_log: list[dict[str, Any]] = Field(default_factory=list)  # deterministic id normalisation record
    reference_quality: Literal["credible", "imperfect_labelled"] = "credible"
    intended_complexity: str | None = None
    observed: dict[str, Any] = Field(default_factory=dict)  # observed complexity + phenomena, set by validation
    provenance: TraceProvenance

    def event(self, eid: str) -> Event:
        for e in self.events:
            if e.id == eid:
                return e
        raise KeyError(eid)

    def index(self, eid: str) -> int:
        for i, e in enumerate(self.events):
            if e.id == eid:
                return i
        raise KeyError(eid)
