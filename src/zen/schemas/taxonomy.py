"""Zen evaluation taxonomy (Axis -> Sub-axis -> Variant) plus rubric metadata.

The source text from `zen_eval_axes.xlsx` is preserved verbatim in `source_text`; rubric fields
are layered on from `registries/evaluation/rubrics/*.yaml` and are never treated as authoritative
until `validation_status == "approved"` (human-reviewed).
"""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

EvalScope = Literal[
    "single_response",
    "single_tool_invocation",
    "response_after_tool_output",
    "multi_event_span",
    "deterministic_tool_rollout",
    "unsupported_frozen_checkpoint",
    "unassigned",
]
EvalMethod = Literal["deterministic", "semantic", "hybrid", "unsupported", "unassigned"]
ValidationStatus = Literal["unscored", "draft_machine", "reviewed", "approved"]
Criticality = Literal["low", "medium", "high", "critical"]


class Rubric(BaseModel):
    """Sub-axis behavioural rubric. Variants are guidance on breadth, never separate evaluation targets."""

    sub_axis_id: str
    evaluation_scope: list[EvalScope] = Field(default_factory=lambda: ["unassigned"])
    applicability: list[str] = Field(default_factory=list)
    # machine-checkable trigger names understood by zen.evaluation.applicability
    triggers: list[str] | list[list[str]] = Field(default_factory=list)
    required_evidence: list[str] = Field(default_factory=list)
    expected_behaviour: list[str] = Field(default_factory=list)
    acceptable_behaviours: list[str] = Field(default_factory=list)
    failure_conditions: list[str] = Field(default_factory=list)
    exceptions: list[str] = Field(default_factory=list)
    evaluation_method: EvalMethod = "unassigned"
    supported_modes: list[Literal["naturalistic", "diagnostic"]] = Field(
        default_factory=lambda: ["naturalistic", "diagnostic"]
    )
    min_coverage: int | None = None
    criticality: Criticality = "medium"
    rubric_version: str = "0"
    validation_status: ValidationStatus = "unscored"
    language_extensions: dict[str, list[str]] = Field(default_factory=dict)
    # auto_on_trigger=True only where the trigger itself is the evidence (e.g. a visible tool timeout),
    # so the sub-axis applies even if no generator proposed it
    auto_on_trigger: bool = False
    requires_reference_speech: bool = False  # only applicable where the reference agent speaks next
    expected_principles: list[str] = Field(default_factory=list)
    runtime_constraints: list[str] = Field(default_factory=list)
    default_assertions: list[dict] = Field(default_factory=list)
    unsupported_reason: str = ""


def trigger_groups(r: "Rubric") -> list[list[str]]:
    """Normalise triggers to alternatives: [[a, b], [c]] means (a AND b) OR c."""
    t = r.triggers
    if not t:
        return [[]]
    return [list(g) for g in t] if isinstance(t[0], list) else [list(t)]


class Variant(BaseModel):
    id: str  # A04.S01.V07
    axis_id: str
    sub_axis_id: str
    number: int
    name: str
    description: str = ""
    source_text: str  # verbatim line from the workbook (guidance only; not an evaluation target)


class SubAxis(BaseModel):
    id: str  # A04.S01
    axis_id: str
    number: int
    name: str
    definition: str = ""
    variants: list[Variant] = Field(default_factory=list)
    rubric: Rubric | None = None

    @property
    def scorable(self) -> bool:
        r = self.rubric
        return bool(r and r.validation_status != "unscored" and r.evaluation_method not in ("unsupported", "unassigned")
                    and "unsupported_frozen_checkpoint" not in r.evaluation_scope)

    @property
    def unsupported(self) -> bool:
        return bool(self.rubric and (self.rubric.evaluation_method == "unsupported" or "unsupported_frozen_checkpoint" in self.rubric.evaluation_scope))


class Axis(BaseModel):
    id: str  # A04
    number: int
    name: str
    sub_axes: list[SubAxis] = Field(default_factory=list)


class Taxonomy(BaseModel):
    version: str
    source_file: str
    source_sha256: str
    axes: list[Axis]

    def variants(self) -> list[Variant]:
        return [v for a in self.axes for s in a.sub_axes for v in s.variants]

    def to_sub_axis(self, any_id: str) -> str:
        """Map a sub-axis id or a (legacy) variant id to its sub-axis id."""
        parts = any_id.split(".")
        return ".".join(parts[:2])

    def variant(self, vid: str) -> Variant:
        for v in self.variants():
            if v.id == vid:
                return v
        raise KeyError(vid)

    def sub_axes(self) -> list[SubAxis]:
        return [s for a in self.axes for s in a.sub_axes]

    def sub_axis(self, sid: str) -> SubAxis:
        for s in self.sub_axes():
            if s.id == sid:
                return s
        raise KeyError(sid)

    def axis(self, aid: str) -> Axis:
        for a in self.axes:
            if a.id == aid:
                return a
        raise KeyError(aid)
