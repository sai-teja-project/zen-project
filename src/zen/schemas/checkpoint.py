"""Frozen checkpoints (unit of benchmark execution) and execution / evaluation records."""
from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

from zen.schemas.trace import Assertion

Verdict = Literal[
    "PASS", "FAIL", "NOT_APPLICABLE", "NOT_OBSERVABLE", "BLOCKED", "INVALID_TEST", "UNSUPPORTED_EXECUTION_MODE"
]


class Message(BaseModel):
    """Provider-neutral chat message seen by a candidate model."""

    role: Literal["system", "user", "assistant", "tool"]
    content: str = ""
    tool_calls: list[dict[str, Any]] = Field(default_factory=list)  # [{id, name, arguments}]
    tool_call_id: str | None = None
    name: str | None = None


class CandidateInput(BaseModel):
    """Everything — and only what — the candidate may see. Serialised separately from hidden data."""

    system_prompt: str
    messages: list[Message]
    tools: list[dict[str, Any]]
    runtime_metadata: dict[str, Any] = Field(default_factory=dict)
    interface_version: str = "llm-interface/v1"


class HiddenCheckpointData(BaseModel):
    reference_continuation: list[dict[str, Any]]  # reference events after the boundary
    assertions: list[Assertion]
    applicable_sub_axis_ids: list[str]
    proposed_sub_axis_ids: list[str]
    rejected_sub_axis_ids: dict[str, str] = Field(default_factory=dict)  # sub-axis -> reason
    applicability_rationale: dict[str, list[str]] = Field(default_factory=dict)  # sub-axis -> the 5 checks passed
    manifestations: dict[str, list[str]] = Field(default_factory=dict)  # sub-axis -> variant ids (descriptive)
    pending_operations: list[dict[str, Any]] = Field(default_factory=list)
    evidence_event_ids: list[str]
    triggers: list[str]
    language: str
    rubric_versions: dict[str, str] = Field(default_factory=dict)
    # qualification record of THIS item (identity.item_key + scoring_version), set only by the measurement gate.
    # Freeze refuses checkpoints without it (unless explicitly frozen as NOT valid for measurement).
    qualification: dict[str, Any] | None = None


class Checkpoint(BaseModel):
    checkpoint_id: str
    parent_trace_id: str
    family_id: str
    scenario_id: str
    domain: str
    language: str
    mode: Literal["naturalistic", "diagnostic"]
    strategy: str
    boundary_event_id: str
    execution_scope: Literal["single_response", "tool_rollout"]
    max_rollout_steps: int = 3
    candidate_input: CandidateInput
    sandbox_snapshot: dict[str, Any]
    fault_plan_remaining: list[dict[str, Any]] = Field(default_factory=list)
    hidden: HiddenCheckpointData
    twin_of: str | None = None  # clean counterfactual twin of a faulted checkpoint
    # dual-prompt evaluation (2026-11-20): identities of the Deployer and Zen prompts for this checkpoint
    # ({mode: {sha256, chars, component_version, provenance}}) and per-mode applicability ({mode: {applicable, reason}}).
    # candidate_input.system_prompt is always the Deployer prompt; the Zen prompt is applied by zen.evaluation.prompt_modes.
    prompt_modes: dict[str, Any] = Field(default_factory=dict)
    mode_applicability: dict[str, Any] = Field(default_factory=dict)
    version: str = "cp/1"


class ToolInvocation(BaseModel):
    id: str
    name: str
    arguments: dict[str, Any]
    result: dict[str, Any] | None = None
    error: dict[str, Any] | None = None
    valid_schema: bool = True
    schema_errors: list[str] = Field(default_factory=list)


class Usage(BaseModel):
    input_tokens: int = 0
    output_tokens: int = 0
    cached_tokens: int = 0          # cache READ tokens (subset of input_tokens)
    cache_write_tokens: int = 0     # cache WRITE tokens (subset of input_tokens)
    reasoning_tokens: int = 0       # hidden reasoning (subset of output_tokens, where the provider reports it)
    latency_ms: float = 0.0
    cost_usd: float = 0.0

    def add(self, o: "Usage") -> "Usage":
        return Usage(
            input_tokens=self.input_tokens + o.input_tokens, output_tokens=self.output_tokens + o.output_tokens,
            cached_tokens=self.cached_tokens + o.cached_tokens, latency_ms=self.latency_ms + o.latency_ms,
            cache_write_tokens=self.cache_write_tokens + o.cache_write_tokens,
            reasoning_tokens=self.reasoning_tokens + o.reasoning_tokens,
            cost_usd=self.cost_usd + o.cost_usd,
        )


class ExecutionRecord(BaseModel):
    run_id: str
    checkpoint_id: str
    benchmark_version: str
    candidate_model: str
    provider: str
    api_params: dict[str, Any]
    system_prompt_sha256: str
    tools_sha256: str
    sandbox_version: str
    seed: int | None = None
    steps: list[dict[str, Any]] = Field(default_factory=list)  # raw responses per rollout step
    final_text: str = ""
    tool_invocations: list[ToolInvocation] = Field(default_factory=list)
    final_state: dict[str, Any] = Field(default_factory=dict)
    usage: Usage = Field(default_factory=Usage)
    error: str | None = None


class SubAxisResult(BaseModel):
    sub_axis_id: str
    verdict: Verdict
    method: str
    rationale: str = ""
    evidence: list[str] = Field(default_factory=list)
    assertion_results: list[dict[str, Any]] = Field(default_factory=list)
    provisional: bool = True  # rubric not human-approved, or judge uncalibrated


class EvaluationRecord(BaseModel):
    run_id: str
    checkpoint_id: str
    candidate_model: str
    language: str
    mode: str
    family_id: str
    parent_trace_id: str
    scenario_id: str
    evaluator_version: str
    judge_model: str | None = None
    results: list[SubAxisResult]
    judge_usage: Usage = Field(default_factory=Usage)
