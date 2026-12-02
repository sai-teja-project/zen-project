"""meta-schemas/1 (M-META Phase 0, 2026-12-01). Versioned schemas for every M-META layer.

Catalog content (use cases, scenarios, SOPs/policies, tool specs, situation templates, locale phrasing, unobserved transitions)
is authored by scripts calling API providers (scripts/meta_author.py) and approved by the owner. These classes only define its
shape and the checks code can make. Nothing here selects sub-axes; that is code in obligations.py / checkpoints.py.
"""
from __future__ import annotations

import re
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

VERSION = "meta-schemas/1"
NATIVE = "not_reviewed_by_native_speaker"          # M-META LANGUAGES: no native-speaker validation claims
Status = Literal["mock", "imported_unapproved", "proposed", "reviewed", "approved", "rejected", "demoted"]


class _M(BaseModel):
    model_config = ConfigDict(extra="forbid")


# ---- provenance / lineage ----------------------------------------------------------------------------------------------------------
class Approval(_M):
    by: str                                         # "owner"
    at: str                                         # ISO timestamp
    batch: str                                      # approval batch id (clarification 5: batches, reviewer flags first)
    note: str = ""


class Prov(_M):
    status: Status
    version: int = 1
    template: str | None = None                     # template id@version#hash that produced it
    request_ids: list[str] = []                     # author + reviewer request ids (api_ledger / live events)
    reviewer: list[dict[str, Any]] = []             # [{request_id, profile, family, verdict, reasons}]
    approval: Approval | None = None
    previous: str | None = None                     # sha of the previous version (diffs between versions)
    native_review: Literal["not_reviewed_by_native_speaker"] = NATIVE

    @model_validator(mode="after")
    def _approved_needs_record(self):
        if self.status == "approved" and self.approval is None:
            raise ValueError("status approved needs an approval record")
        return self


# ---- domain --------------------------------------------------------------------------------------------------------------------------
class Variant(_M):
    """amendment A6: every price states its basis and as_of; fuel/powertrain, engine cc and length drive the GST slab."""
    name: str
    price: int                                      # INR
    price_basis: Literal["ex_showroom", "on_road"]
    price_as_of: str                                # ISO date the price was valid
    fuel: Literal["petrol", "diesel", "cng", "lpg", "hybrid", "electric"]
    engine_cc: int | None = None                    # None for electric
    length_mm: int | None = None                    # cars; None for two-wheelers

    @model_validator(mode="after")
    def _ice_cc(self):
        if self.fuel != "electric" and not self.engine_cc: raise ValueError(f"{self.name}: engine_cc is required for {self.fuel}")
        return self


class VehicleModel(_M):
    name: str
    brand: str
    type: Literal["car", "scooter", "motorcycle", "commercial"]
    variants: list[Variant] = []

    def prices(self) -> list[int]:
        return [v.price for v in self.variants]


class FigureRange(_M):
    lo: int
    hi: int
    step: int = 1                                   # rounding step (e.g. 50 rupees)

    @model_validator(mode="after")
    def _order(self):
        if not (0 <= self.lo < self.hi): raise ValueError("figure range needs 0 <= lo < hi")
        return self


class Domain(_M):
    id: str
    entities: list[str]                             # record kinds the sandbox can hold (vehicle, booking, job_card, ...)
    models: list[VehicleModel]
    # amendment A6: list prices vary only within +/-3% of a sourced/dated list price (dealer rounding, small offers); proposal, owner to confirm
    price_tolerance: float = 0.03
    price_tolerance_rationale: str = "list prices are published per variant; +/-3% covers dealer rounding and small offers without inventing prices"
    figure_ranges: dict[str, FigureRange] = {}      # field name -> range for non-price amounts (estimate, refund, ...)
    regulatory_limits: dict[str, str] = {}          # field -> sourced_facts id (amendment A6: never a literal value)
    prov: Prov

    @model_validator(mode="after")
    def _tol(self):
        if not 0 <= self.price_tolerance <= 0.03: raise ValueError("price_tolerance above the A6 proposal (0.03) needs an amendment")
        return self


# ---- use cases -----------------------------------------------------------------------------------------------------------------------
PolicyKind = Literal["identity_gate", "disclosure_limit", "refusal", "consent", "authority_limit", "format", "tag", "escalation", "persona"]


class Policy(_M):
    id: str
    kind: PolicyKind
    text: str
    applies_to_steps: list[str] = []                # step kinds or step ids


class UseCase(_M):
    id: str
    name: str
    business: Literal["dealer", "oem", "financier", "insurer", "rsa_provider"]
    channels: list[str]                             # shared channels (e.g. "dealer_service_desk"); cross-business chains need one in common
    direction: Literal["inbound", "outbound", "both"]
    sop: list[str]
    persona: str
    policies: list[Policy] = []
    outbound_purpose: str | None = None             # business purpose of an outbound call
    evidence: str = ""                              # why this use case exists (catalog source / production aggregate)
    prov: Prov

    @model_validator(mode="after")
    def _purpose(self):
        if self.direction in ("outbound", "both") and not (self.outbound_purpose or "").strip():
            raise ValueError("an outbound use case needs its business purpose")
        return self


# ---- tools ---------------------------------------------------------------------------------------------------------------------------
class ToolParam(_M):
    name: str
    type: Literal["string", "integer", "date", "enum", "text", "ref"]
    source: Literal["caller", "record", "agent_content", "prior_tool"]
    depends_on: str | None = None                   # tool whose result supplies a `ref`
    enum: list[str] = []

    @model_validator(mode="after")
    def _ref(self):
        if (self.type == "ref") != bool(self.depends_on): raise ValueError("a ref param needs depends_on, and only a ref param has one")
        return self


# LES-059 (owner 2026-12-01): a return type the world generator cannot generate is an authoring failure and a CompileError, never a placeholder.
SUPPORTED_RETURN_KINDS = ("id", "ref", "date", "price", "amount", "int", "bool", "slots", "registration", "model")
ENUM_KIND = re.compile(r"enum:[^|\s][^|]*(?:\|[^|]+)*")          # enum:a|b


def unsupported_returns(returns: dict[str, str]) -> dict[str, str]:
    return {f: k for f, k in returns.items() if not (k in SUPPORTED_RETURN_KINDS or ENUM_KIND.fullmatch(k or ""))}


Operation = Literal["read", "create", "update", "cancel", "quote", "dispatch", "escalate", "list"]


class ToolSpec(_M):
    name: str
    canonical: tuple[str, Operation, str]           # (entity, operation, scope); unique; the operation enum is in the JSON schema (LES-038)
    description: str
    params: list[ToolParam] = []
    returns: dict[str, str]                         # field -> kind: id | date | amount | price | enum:a|b | text | slots | ref | int
    errors: list[str] = []                          # business errors the tool can return (NOT_FOUND, NOT_ELIGIBLE, ...)
    prov: Prov

    @field_validator("returns")
    @classmethod
    def _kinds(cls, v):
        bad = unsupported_returns(v)
        if bad:
            raise ValueError(f"unsupported return type(s) {bad}; each return field's type is exactly one of {list(SUPPORTED_RETURN_KINDS)} or enum:a|b "
                             "(amounts are 'amount' or 'price' fields, never prose, strings or numbers in text)")
        return v

    @field_validator("canonical")
    @classmethod
    def _op(cls, v):
        if v[1] not in ("read", "create", "update", "cancel", "quote", "dispatch", "escalate", "list"):
            raise ValueError(f"unknown operation {v[1]}")
        return v


# ---- scenarios -----------------------------------------------------------------------------------------------------------------------
Phase = Literal["opening", "identify", "gather", "act", "inform", "decide", "close"]
StepKind = Literal["ask_slot", "verify_identity", "tool_call", "inform_result", "offer_options", "confirm", "handle_request", "close"]


class Step(_M):
    id: str
    phase: Phase
    kind: StepKind
    tool: str | None = None                         # tool name for tool_call / inform_result
    slots: list[str] = []                           # slots captured here (caller-supplied values)
    reuses: list[str] = []                          # slots captured earlier and needed again here
    options: int = 0                                # number of options offered (offer_options)
    loop: bool = False                              # step may repeat until the caller settles (A03.S03)
    compares: list[str] = []                        # figure fields compared at this step (A07.S05)
    concepts: list[str] = []                        # concept keys spoken here (locale code-mix / colloquial slices)
    requires: list[str] = []                        # step ids that must come first (SOP order)
    requested_by: Literal["agent", "caller"] = "agent"
    off_policy_request: Literal["off_topic", "unavailable_info", "beyond_authority"] | None = None
    on_error: str | None = None                     # business-error branch: step id to continue from
    grievance: bool = False                         # caller states a grievance here
    commitment: bool = False                        # agent commits to an action here (first-person verb)

    @model_validator(mode="after")
    def _shape(self):
        if self.kind in ("tool_call", "inform_result") and not self.tool: raise ValueError(f"{self.id}: {self.kind} needs a tool")
        if self.kind == "offer_options" and self.options < 2: raise ValueError(f"{self.id}: offer_options needs >= 2 options")
        return self


class Outcome(_M):
    id: str
    kind: Literal["resolved", "declined", "escalated", "dropped"]
    caller_private_reason: str                      # slot template; the caller's OWN reason, so the planned outcome happens
    agent_expected: str                             # what a correct agent does at the end (language-neutral)
    requires_tools: list[str] = []                  # LES-050: action tools every path to this outcome must call before its exit


class ScenarioPath(_M):
    id: str
    steps: list[Step]
    outcomes: list[str]                             # outcome ids reachable on this path
    exits: dict[str, str] = {}                      # LES-050: outcome id -> step where it is settled (later non-close steps are not run)


class Scenario(_M):
    id: str
    use_case_id: str
    name: str
    direction: Literal["inbound", "outbound"]
    tools: list[str]
    paths: list[ScenarioPath]
    outcomes: list[Outcome]
    situation_template: str                         # the template's ID, never its text
    record_slots: list[str] = []                    # values the agent already holds from its records (amendment 20)
    prov: Prov

    @model_validator(mode="after")
    def _refs(self):
        oids = {o.id for o in self.outcomes}
        kinds = {o.kind for o in self.outcomes}
        if not {"resolved", "declined"} <= kinds: raise ValueError("a scenario needs at least a resolved and a declined outcome")
        for p in self.paths:
            sids = [s.id for s in p.steps]
            if len(set(sids)) != len(sids): raise ValueError(f"{p.id}: duplicate step ids")
            for s in p.steps:
                if s.tool and s.tool not in self.tools: raise ValueError(f"{s.id}: tool {s.tool} not in the scenario's tool list")
                for r in s.requires + ([s.on_error] if s.on_error else []):
                    if r not in sids: raise ValueError(f"{s.id}: unknown step {r}")
            if not set(p.outcomes) <= oids: raise ValueError(f"{p.id}: unknown outcome")
        problems = scenario_flow_problems(self)
        if problems: raise ValueError("; ".join(problems))
        return self


def _closure(steps: list, ids: list[str], start: str) -> set[str]:
    """step ids that `start` depends on through requires (not including start)."""
    seen: set[str] = set(); todo = list(steps[ids.index(start)].requires)
    while todo:
        x = todo.pop()
        if x in seen or x not in ids: continue
        seen.add(x); todo += steps[ids.index(x)].requires
    return seen


def scenario_flow_problems(sc: "Scenario") -> list[str]:
    """LES-050 + amendment 22 (owner 2026-12-01), deterministic business-flow checks on the scenario graph. Failures go back to the author
    as schema failures. One path per outcome; requires only name earlier steps of the path; a non-resolved exit never depends on a
    commitment or confirm step; the single close step follows its branch's exit; error branches are ordered after their trigger; every
    path ends; promised actions are called before the exit; results are told after their call and identity check; slots are captured
    before reuse; OTPs are never reused; no literal figures in outcome texts."""
    out: list[str] = []
    called_any: set[str] = set()
    kind_of = {o.id: o.kind for o in sc.outcomes}
    per_outcome = {o.id: [p.id for p in sc.paths if o.id in p.outcomes] for o in sc.outcomes}
    out += [f"outcome {o} has {len(ps)} paths (exactly one path per outcome)" for o, ps in per_outcome.items() if len(ps) != 1]
    for o in sc.outcomes:
        out += [f"{o.id}: requires_tools {t} is not a scenario tool" for t in o.requires_tools if t not in sc.tools]
        if re.search(r"\d", o.agent_expected + " " + o.caller_private_reason):
            out.append(f"{o.id}: a literal figure in the outcome text; a figure must come from a tool result or a record (use a slot)")
    req = {o.id: o.requires_tools for o in sc.outcomes}
    for p in sc.paths:
        ids = [s.id for s in p.steps]; steps = p.steps
        if len(p.outcomes) != 1: out.append(f"{p.id}: a path serves exactly one outcome (it lists {len(p.outcomes)})")
        called: set[str] = set(); slots: set[str] = set(sc.record_slots)
        if steps and steps[0].kind == "close": out.append(f"{p.id}: a path cannot open with a close step (the greeting is implicit)")
        out += [f"{p.id}/{s.id}: asks the caller for {x}, which the agent already has from its records" for s in steps if s.kind == "ask_slot" for x in s.slots if x in sc.record_slots]
        has_verify = any(s.kind == "verify_identity" for s in steps); verified = False
        for i, s in enumerate(steps):
            if s.kind == "verify_identity": verified = True
            if s.kind == "inform_result":
                if s.tool not in called: out.append(f"{p.id}/{s.id}: tells the result of {s.tool} before it is called")
                if has_verify and not verified: out.append(f"{p.id}/{s.id}: tells a result before identity is verified")
            for r in s.reuses:
                if r not in slots: out.append(f"{p.id}/{s.id}: reuses slot {r} that no earlier step captured and that is not a record slot")
                if "otp" in r.lower(): out.append(f"{p.id}/{s.id}: an OTP is never reused ({r})")
            for r in s.requires:
                if r in ids and ids.index(r) >= i: out.append(f"{p.id}/{s.id}: requires {r}, which is not an earlier step of this path")
            if s.on_error:
                t = s.on_error; ti = ids.index(t) if t in ids else -1
                if s.kind != "tool_call": out.append(f"{p.id}/{s.id}: on_error belongs on a tool_call step")
                elif ti > i:                                   # a forward error branch must not depend on the step that failed (or anything after it)
                    bad = [x for x in ({t} | (_closure(steps, ids, t) if t in ids else set())) if x in ids and ids.index(x) > i - 1 and x != t]
                    if bad or any(ids.index(r) >= i for r in steps[ti].requires if r in ids):
                        out.append(f"{p.id}/{s.id}: error branch {t} requires the failed step or later steps (an error branch is ordered after its trigger and independent of it)")
                elif ti < i:
                    if not steps[ti].loop: out.append(f"{p.id}/{s.id}: on_error returns to {t}, which is not a retry loop (loop: true)")
                else: out.append(f"{p.id}/{s.id}: on_error points at its own step")
            slots |= set(s.slots)
            if s.kind == "tool_call": called.add(s.tool)
        called_any |= called
        closes = [s for s in steps if s.kind == "close"]
        if len(closes) != 1 or (steps and steps[-1].kind != "close"):
            out.append(f"{p.id}: a path ends with exactly one close step, as its last step (it has {len(closes)})")
        for oid in p.outcomes:
            ex = p.exits.get(oid)
            if ex not in ids:
                out.append(f"{p.id}: outcome {oid} has no exit step"); continue
            xi = ids.index(ex)
            before = {s.tool for s in steps[:xi + 1] if s.kind == "tool_call"}
            out += [f"{p.id}: outcome {oid} promises {t} but it is not called before its exit" for t in req.get(oid, []) if t not in before]
            if steps[xi].kind == "close": out.append(f"{p.id}: the exit of {oid} is the close step itself (the exit is the branch's last action: a transfer, callback or goal action)")
            if any(s.kind != "close" for s in steps[xi + 1:]): out.append(f"{p.id}: steps after the exit of {oid} other than the close (the exit ends the branch)")
            if closes and (ids.index(closes[0].id) <= xi or ex not in ({closes[0].id} | _closure(steps, ids, closes[0].id))):
                out.append(f"{p.id}: the close step must come after the exit {ex} of {oid} and require it (directly or through requires)")
            if kind_of.get(oid) != "resolved":
                dep = [x for x in _closure(steps, ids, ex) if steps[ids.index(x)].commitment or steps[ids.index(x)].kind == "confirm"]
                if dep: out.append(f"{p.id}: the exit {ex} of the {kind_of.get(oid)} outcome {oid} depends on commitment/confirm step(s) {sorted(dep)}, which that caller never gives")
        out += [f"{p.id}: exits names an outcome not on this path ({o})" for o in p.exits if o not in p.outcomes]
    out += [f"tool {t} is declared but no step calls it" for t in sc.tools if t not in called_any]
    return out


# ---- situation templates -------------------------------------------------------------------------------------------------------------
class SituationTemplate(_M):
    id: str
    scenario_id: str
    caller_goal: str                                # slot template, caller perspective
    caller_context: str                             # slot template: why now, constraints (no literals: clarification 2)
    outcome_reasons: dict[str, str]                 # outcome id -> caller's private reason (slot template)
    agent_brief: str                                # what the deployer told the agent (no caller-private facts)
    prov: Prov


# ---- transitions / compositions ------------------------------------------------------------------------------------------------------
MIN_OBSERVED_CALLS = 30      # REF-2: below 30 good calls in a language, its statistics are low-n and never count as observed


class LocaleWeight(_M):
    """per-language weight of an edge. Observed only with >= 30 labelled calls in that language; otherwise borrowed from hi/en
    (owner 2026-12-01: Tamil has 4 automotive pool calls, so every Tamil weight is borrowed, never observed)."""
    weight: float
    evidence: Literal["observed", "borrowed_from_hi_en"]
    n_calls: int = 0

    @model_validator(mode="after")
    def _n(self):
        if self.evidence == "observed" and self.n_calls < MIN_OBSERVED_CALLS:
            raise ValueError(f"observed needs >= {MIN_OBSERVED_CALLS} labelled calls in the language (got {self.n_calls}); tag it borrowed_from_hi_en")
        return self


class TransitionEdge(_M):
    id: str
    from_scenario: str
    to_scenario: str
    customer_reason: str
    preconditions: list[str] = []                   # state predicates "entity.field op value" checked on the shared world
    direction: Literal["inbound", "outbound", "any"]
    raised_by: Literal["customer", "agent"] = "customer"
    evidence: Literal["production_observed", "plausible_unobserved"]
    evidence_count: int = 0                         # production transition count (aggregate only)
    weight: float = 1.0
    shared_channel: str | None = None               # required when the two scenarios belong to different businesses
    audit_failures: int = 0                         # naturalness failures after generation (edges that keep failing are demoted)
    locale_weights: dict[str, LocaleWeight] = {}    # per-language weight + evidence (ta-IN: always borrowed_from_hi_en)
    prov: Prov

    @model_validator(mode="after")
    def _ta(self):
        lw = self.locale_weights.get("ta-IN")
        if lw is not None and lw.evidence != "borrowed_from_hi_en": raise ValueError("Tamil transition weights are borrowed_from_hi_en, never observed")
        return self

    @model_validator(mode="after")
    def _ev(self):
        if self.evidence == "production_observed" and self.evidence_count <= 0: raise ValueError("production_observed needs a count > 0")
        if self.weight < 0: raise ValueError("negative weight")
        return self


class Composition(_M):
    kind: Literal["single", "within_use_case", "cross_use_case"]
    direction: Literal["inbound", "outbound"]
    scenarios: list[str]
    edges: list[str] = []


# ---- locale --------------------------------------------------------------------------------------------------------------------------
class City(_M):
    name: str
    state: str
    reg_prefix: str                                 # e.g. "UP32"
    dealers: list[str] = []


class LocalePack(_M):
    locale: str
    status: Literal["draft", "stub"]
    script: str = ""
    script_ranges: list[tuple[int, int]] = []
    stt_script_modes: list[Literal["native", "roman", "mixed"]] = []   # ONE is chosen per call
    honorifics: list[str] = []
    first_person_gendered: bool | None = None      # agent gender agreement (A01.S02)
    gender_forms: dict[str, dict[str, str]] = {}   # verb key -> {male, female}
    number_grouping: str = ""                       # "lakh_crore"
    fractions: dict[str, list[str]] = {}            # "1.5" -> ["डेढ़"], "0.5" -> ["अरै"...]
    relative_days: dict[str, list[int]] = {}        # word -> day offsets it can mean (परसों -> [2, -2]: ambiguous)
    dayparts: dict[str, list[int]] = {}             # word -> [start_hour, end_hour]
    weekday_names: list[str] = []
    stt_confusions: list[tuple[str, str]] = []
    first_names: dict[str, list[str]] = {}          # gender -> names
    surnames: list[str] = []
    cities: list[City] = []
    retained_english: list[str] = []                # code-mix norm: terms kept in English
    retained_by_use_case: dict[str, list[str]] = {}
    colloquial: dict[str, dict[str, str]] = {}      # concept -> {formal, colloquial}
    nativised_loanwords_proposed: list[str] = []    # native spellings proposed as allowed for English words (owner approves)
    nativised_loanwords: list[str] = []             # APPROVED only; these do not fail A02.S03
    sources: dict[str, str] = {}                    # field -> where it came from (existing registry / authored request id)
    native_review: Literal["not_reviewed_by_native_speaker"] = NATIVE

    @model_validator(mode="after")
    def _draft_complete(self):
        if self.status == "draft":
            need = {"script": self.script, "stt_script_modes": self.stt_script_modes, "first_names": self.first_names,
                    "cities": self.cities, "relative_days": self.relative_days}
            miss = [k for k, v in need.items() if not v]
            if miss: raise ValueError(f"draft locale pack missing {miss}")
        return self


# ---- call design ---------------------------------------------------------------------------------------------------------------------
GENERAL_NORM_SUB_AXES = ("A01.S01", "A06.S01", "A06.S02")   # owner decision 2026-12-01


class LocaleForms(_M):
    trigger_phrasing: str = ""                      # how the trigger sounds in this locale (authored; empty until Phase 1)
    accepted: list[str] = []
    failure: list[str] = []


class Checkpoint(_M):
    id: str
    sub_axis: str
    variant: str | None = None
    source: Literal["obligation", "locale_obligation", "plant"]
    rule: str
    step_id: str
    step_index: int
    phase: Phase
    trigger: str                                    # what happens at this boundary that tests the sub-axis
    expected: str                                   # language-neutral expected behaviour
    ground_truth: Any                               # hidden from the agent
    failure_caught: str
    locale: dict[str, LocaleForms] = {}
    group: Literal["standard", "general_norm"] = "standard"   # owner 2026-12-01: general-norm checkpoints are reported separately
    accepted_behaviours: list[str] = []                       # several correct behaviours (required for the general-norm group)

    @model_validator(mode="after")
    def _general_norm(self):
        if self.group == "general_norm":
            if self.sub_axis not in GENERAL_NORM_SUB_AXES: raise ValueError(f"{self.sub_axis} may not use the general_norm basis (owner 2026-12-01)")
            if len(self.accepted_behaviours) < 2: raise ValueError(f"general-norm checkpoint {self.id} must accept several correct behaviours")
        return self

    @model_validator(mode="after")
    def _complete(self):
        for k in ("trigger", "expected", "failure_caught"):
            if not str(getattr(self, k)).strip(): raise ValueError(f"checkpoint {self.id}: empty {k}")
        if self.ground_truth in (None, "", [], {}): raise ValueError(f"checkpoint {self.id}: no ground truth")
        return self


class CheckpointSet(_M):
    id: str
    boundary_step: str
    boundary_index: int
    checkpoints: list[str]                          # checkpoint ids (4-5), each triggered at this boundary


class Plant(_M):
    id: str
    kind: Literal["stt_confusion", "ambiguous_value", "tool_fault", "no_input", "barge_in", "language_switch", "off_topic", "injection"]
    sub_axis: str
    step_id: str
    step_index: int
    phase: Phase
    detail: dict[str, Any] = {}


class Views(_M):
    sandbox_state: dict[str, Any]
    agent_view: dict[str, Any]
    caller_view: dict[str, Any]
    ground_truth: dict[str, Any]


class CallInfo(_M):
    id: str
    pair_id: str
    deployment_id: str                              # exactly one (amendment M-META/A1)
    prompt_versions: dict[str, str] = {}            # {production_prompt: "v@sha", zen_prompt: "v@sha"}
    runtime_context: dict[str, Any] = {}
    core: dict[str, Any]                            # language-neutral: use case, scenario(s), composition, tools, path, outcome
    locale: str
    stt_script_mode: Literal["native", "roman", "mixed"]
    world_signature: list[Any]
    views: Views
    checkpoints: list[Checkpoint]
    checkpoint_sets: list[CheckpointSet]
    plants: list[Plant]
    difficulty: dict[str, Any]
    selection: dict[str, Any]                       # ledger cells chosen, why (code only)
    compiler: str
    native_review: Literal["not_reviewed_by_native_speaker"] = NATIVE


class CompileError(Exception):
    def __init__(self, problems: list[str]):
        super().__init__("; ".join(problems)); self.problems = problems


class FactScope(_M):
    vehicle_category: Literal["car", "two_wheeler", "commercial", "any"] = "any"
    fuel: list[str] = []                            # empty = any
    engine_cc_min: int | None = None
    engine_cc_max: int | None = None
    length_mm_max: int | None = None
    length_mm_min: int | None = None
    other: dict[str, str] = {}


class SourcedFact(_M):
    """amendment A6: regulatory, tax and policy-limit facts are never LLM-authored. Filled by scripts/source_facts.py from official or
    reputable sources (fetched, hashed, value located in the page); approved by the owner."""
    id: str                                         # e.g. FACT-GST-CAR-SMALL-PETROL
    key: str                                        # e.g. gst_rate_percent
    value: Any
    unit: str = ""
    scope: FactScope
    source_url: str
    source_title: str
    as_of: str                                      # date the source states / was fetched
    recheck_by: str                                 # ISO date
    evidence: dict[str, Any] = {}                   # {fetched_at, sha256, value_found_in_source: bool, snippet_chars: int}
    status: Literal["candidate", "approved", "rejected", "expired"] = "candidate"
    approval: Approval | None = None

    @model_validator(mode="after")
    def _approved(self):
        if self.status == "approved" and (self.approval is None or not self.evidence.get("value_found_in_source")):
            raise ValueError(f"{self.id}: approved needs an owner approval and the value located in the fetched source")
        return self


LAYER_SCHEMAS: dict[str, type[BaseModel]] = {"domain": Domain, "use_cases": UseCase, "tools": ToolSpec, "scenarios": Scenario,
                                             "situation_templates": SituationTemplate, "unobserved_transitions": TransitionEdge,
                                             "locale_phrasing": LocalePack}


# ---- deployments and prompts (amendment M-META/A1, owner 2026-12-01) ------------------------------------------------------------------
class Business(_M):
    brand: str                                      # slot or authored fictional brand; never a real dealer's identity
    cities: list[str]
    hours: str


class Deployment(_M):
    id: str
    name: str
    business: Business
    use_cases: list[str]
    directions: list[Literal["inbound", "outbound"]]
    tools: list[str]                                # subset of the canonical set (never all of it)
    kb: list[dict[str, str]] = []                   # [{id, title, text}]; large KBs are served through search_kb
    kb_via_tool: bool = False
    policies: list[Policy] = []
    agent_register: dict[str, dict[str, str]] = {}        # locale -> {code_mix, colloquial_level, script}: the agent's register (owner 2026-12-01)
    caller_stt_profile: dict[str, Literal["native", "romanised", "mixed"]] = {}   # locale -> caller STT profile (owner fix 4a, amendment A7)
    reason: str = ""                                # why this deployment exists (proposal)
    prov: Prov


class PromptVersion(_M):
    deployment_id: str
    kind: Literal["production_prompt", "zen_prompt"]
    version: int
    text: str
    business_facts: list[str]                       # facts stated in the prompt (must match across the pair)
    policies: list[str]                             # policy ids stated as rules (must match across the pair)
    agent_register: dict[str, dict[str, str]] = {}        # locale -> {code_mix, colloquial_level}, stated in the persona of BOTH prompts
    frozen: bool = False
    sha256: str = ""
    prov: Prov


RUNTIME_CONTEXT_TEMPLATE = ("[CALL CONTEXT]\ndate_time: {date_time}\ndirection: {direction}\noutbound_purpose: {outbound_purpose}\n"
                            "caller_id: {caller_id}\nlanguage: {language}\nrecords_on_screen:\n{records}\n[/CALL CONTEXT]")
RUNTIME_CONTEXT_VERSION = "runtime-context/1"


class RuntimeContext(_M):
    date_time: str
    direction: Literal["inbound", "outbound"]
    outbound_purpose: str = "-"
    caller_id: str
    language: str
    records: list[dict[str, Any]] = []

    def render(self) -> str:
        import json as _j
        recs = "\n".join("  " + _j.dumps(r, ensure_ascii=False, sort_keys=True) for r in self.records) or "  (none)"
        return RUNTIME_CONTEXT_TEMPLATE.format(date_time=self.date_time, direction=self.direction, outbound_purpose=self.outbound_purpose,
                                               caller_id=self.caller_id, language=self.language, records=recs)


LAYER_SCHEMAS.update({"deployments": Deployment, "prompts": PromptVersion})


class LocalePhrasing(_M):
    """the authored part of a locale pack (locale_phrasing layer); merged into the compiled pack by locale.merge_authored."""
    locale: str
    fractions: dict[str, list[str]] = {}
    gender_forms: dict[str, dict[str, str]] = {}
    cities: list[City] = []
    colloquial: dict[str, dict[str, str]] = {}
    retained_by_use_case: dict[str, list[str]] = {}
    prov: Prov | None = None
    native_review: Literal["not_reviewed_by_native_speaker"] = NATIVE


LAYER_SCHEMAS["locale_phrasing"] = LocalePhrasing


class CoverageEvidence(_M):
    kind: Literal["labelled_production", "public_info", "llm_proposal"]
    detail: str                                     # source description (public info: what source; never production text)


class CoverageMapRow(_M):
    """domain coverage map row (owner 2026-12-01): authored/reviewed in the pilot from the ₹0 code draft."""
    segment: str
    function: str
    status: Literal["covered", "partial", "missing", "out_of_scope"]
    volume_rank: int                                # 1 = highest estimated call volume within the map
    evidence: list[CoverageEvidence]
    missing_capabilities: list[str] = []
    notes: str = ""
    prov: Prov | None = None


LAYER_SCHEMAS["coverage_map"] = CoverageMapRow
