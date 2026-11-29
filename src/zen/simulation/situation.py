"""Situation contract (2026-11-19): a validated, provenance-tagged business world plus a customer's private life
around it. It gives reasons for different decisions; it never prescribes a trajectory or an outcome.

Hand-built controls (registries/domains/<d>/situations/*.yaml) and, later, the autonomous synthesizer produce this
same format. `validate` runs before any realisation; failing situations are reported, never repaired by hand."""
from __future__ import annotations

import copy
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, Field

from zen.paths import PROMPTS

Provenance = Literal["supplied", "derived", "empirical", "practitioner", "assumed"]
EFFECT_KINDS = ("customer_information", "sandbox_fault", "record_change", "channel")


class Objective(BaseModel):
    id: str
    text: str
    priority: Literal["must", "want", "nice"] = "want"
    flexible: bool = True


class Belief(BaseModel):
    text: str
    true_in_world: bool | None = None          # False = a misconception the world contradicts; None = not checkable
    source: str = ""                           # where the customer got it (an earlier call, a friend, an advert)


class CustomerPrivate(BaseModel):
    persona: str                               # who they are, in plain words (age, occupation, situation)
    objectives: list[Objective]
    beliefs: list[Belief] = Field(default_factory=list)
    history: list[str] = Field(default_factory=list)          # prior experiences and promises received
    knows: list[str] = Field(default_factory=list)
    does_not_know: list[str] = Field(default_factory=list)
    constraints: list[str] = Field(default_factory=list)      # money, time, people to consult
    preferences: list[str] = Field(default_factory=list)
    decision_rules: list[str] = Field(default_factory=list)   # "will not pay above X without asking spouse"
    trust: str = "neutral"                                     # starting trust in the business, with a reason
    # 2026-11-22 opportunity-design/1: private intentions with their own reason [{id, what, why, when}]; the customer
    # decides whether and when to act on them (agency) and logs it in its decision ("intention": id)
    intentions: list[dict[str, Any]] = Field(default_factory=list)


class WorldEvent(BaseModel):
    """Declared external development the director MAY trigger (method C). Effects act only on customer information,
    the sandbox, records or the channel; never on dialogue or decisions."""
    id: str
    description: str
    precondition: dict[str, Any] = Field(default_factory=dict)   # {min_turn, after_tool, customer_decision_open}
    effect: dict[str, Any]                                        # {kind, ...}
    max_times: int = 1
    schedule: Literal["director", "deterministic"] = "director"   # deterministic: fires as soon as preconditions hold


class Situation(BaseModel):
    id: str
    name_slots: dict[str, str] = {}          # name-slots/1: slot -> gender of the person; names are filled per call
    title: str
    status: Literal["draft", "approved"] = "draft"
    domain: str = "automotive"
    archetype: str                                 # executable ScenarioDefinition id (sandbox, tools, policies)
    language: str
    seed: int = 1
    # Hidden author/planner metadata (e.g. the coverage deficits a synthesized situation was steered towards). NEVER
    # passed to customer, agent, director or reviewers; customer_view is an allowlist and does not include it.
    generation_intent: dict[str, Any] = Field(default_factory=dict)
    # naturalistic: plausible ordinary calls (frequencies may be read as realistic); diagnostic: deliberately constructed
    # circumstances (scheduled faults, attack setups) whose event frequencies must NOT be read as production prevalence
    population: Literal["naturalistic", "diagnostic"] = "naturalistic"
    direction: Literal["inbound", "outbound"] | None = None
    # Who actually answers an outbound call and what is already established (recipient-disclosure/1, 2026-11-22):
    # {answered_by: intended | third_party, relation: "<e.g. spouse>", authorised: bool (the customer authorised this
    #  person for this matter), identity_established: bool (e.g. a callback the customer requested and confirmed on this
    #  number), disclosure: after_identity | immediate (business-documented reason)}. The customer simulator plays whoever
    # answers; the validator applies the matching disclosure rule.
    recipient: dict[str, Any] = Field(default_factory=dict)
    config: dict[str, Any] = Field(default_factory=dict)          # ScenarioConfig overrides (business, business_system)
    state_overrides: dict[str, Any] = Field(default_factory=dict) # dotted path in the sandbox initial state -> value
    customer: CustomerPrivate
    customer_reason_for_call: str                                  # their own ordinary reason (private)
    speech_profile: dict[str, Any] = Field(default_factory=dict)
    channel: dict[str, Any] = Field(default_factory=dict)          # noise, line_quality, background, device
    legitimate_outcomes: list[dict[str, str]]                      # [{outcome, when}] reviewers only
    world_events: list[WorldEvent] = Field(default_factory=list)
    provenance: dict[str, Provenance] = Field(default_factory=dict)  # top-level field / dotted path -> tag
    assumptions: list[str] = Field(default_factory=list)
    # identifier-like values in this file that are synthetic BY PROVENANCE (authored for the situation); only these
    # (and the synthetic world state) may pass the outbound privacy gate
    synthetic_identifiers: list[str] = Field(default_factory=list)
    # 2026-11-22 (final qualification). Composition branch selected from the customer's actual problem (archetypes whose
    # composition declares branch_selection): {by, problem, description, branch: [scenario ids], allowed: {tool: {arg: [..]}}}
    composition_branch: dict[str, Any] = Field(default_factory=dict)
    # Catalogue provenance: {catalog_scenarios, composite, transitions: [{from, to, reason}], single_workflow: bool,
    # source: hand_written_archetype | grounded_composition, synthesized_extensions: [..]}
    catalog_provenance: dict[str, Any] = Field(default_factory=dict)
    # Hidden opportunity designs (zen.simulation.opportunity_design): [{sub_axis, mechanism, ...}]. Author intent only:
    # never shown to the agent, never credited as coverage (credit comes only from realised, qualified opportunities).
    opportunity_designs: list[dict[str, Any]] = Field(default_factory=list)
    # grounding/1 (2026-11-22): deliberate departures from the business world, declared by the situation author and never
    # repaired: [{kind: wrong_identifier | unauthorized_recipient | failed_lookup | unknown_to_customer, identifier, reason}]
    grounding_exceptions: list[dict[str, Any]] = Field(default_factory=list)
    # sandbox lookup semantics written into the world's context (1 = as frozen traces were generated; 2 = canonical
    # identifier/catalogue matching with informative misses). New situations use 2.
    sandbox_semantics: int = 1


def load(path: str | Path, fill: bool = True) -> Situation:
    """fill=True (default): name slots get names from the situation language's pool (deterministic by id). v2 code-built calls load
    with fill=False and fill from the plan's language and persona (v2_run.localise)."""
    d = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if fill:
        from zen.simulation.name_slots import fill as _fill, values as _vals
        d = _fill(d, _vals(d, d.get("language") or "hi-IN", None, d.get("id") or str(path)))
    from zen.registries.domain import contract_overlay
    for old, new in ((contract_overlay(d.get("domain", "automotive")).get("situations") or {}).get(d.get("id"), {}).get("beliefs_replace") or {}).items():
        hit = [b for b in d["customer"]["beliefs"] if " ".join(b["text"].split()) == old]
        if len(hit) != 1:
            raise ValueError(f"contract overlay: belief matched {len(hit)} entries in {d.get('id')}")
        hit[0]["text"] = new
    return Situation.model_validate(d)


def situations_dir(domain: str = "automotive") -> Path:
    return PROMPTS.parent / "registries" / "domains" / domain / "situations"


def _set(d: dict, dotted: str, value: Any) -> bool:
    keys = dotted.split("."); cur = d
    for k in keys[:-1]:
        if not isinstance(cur, dict) or k not in cur:
            return False
        cur = cur[k]
    if not isinstance(cur, dict) or keys[-1] not in cur:
        return False
    cur[keys[-1]] = value
    return True


def build(sit: Situation):
    """The business world for this situation: the existing world construction + validated state overrides."""
    from zen.generation.world import build_world
    from zen.schemas.config import ScenarioConfig
    cfg = ScenarioConfig(domain=sit.domain, scenario_id=sit.archetype, language=sit.language, seed=sit.seed,
                         config_id=f"SIT-{sit.id}", family_id=f"SIT-{sit.id}", **sit.config)
    w = build_world(cfg)
    state = copy.deepcopy(w.initial_state)
    for path, v in sit.state_overrides.items():
        if not _set(state, path, v):
            raise ValueError(f"state override path does not exist in the world: {path}")
    if sit.sandbox_semantics and sit.sandbox_semantics != 1:
        state.setdefault("context", {})["sandbox_semantics"] = sit.sandbox_semantics
    w.initial_state = state
    return w


def fault_mode() -> str:
    """ZEN_FAULT_TARGETS. "any" (default): a planned fault may hit any mutating tool. "expected": only a tool the package's calls nearly always use."""
    import os
    m = os.environ.get("ZEN_FAULT_TARGETS", "any")
    if m not in ("any", "expected"):
        raise ValueError(f"unknown ZEN_FAULT_TARGETS {m!r}")
    return m


def expected_fault_tools(archetype: str, domain: str = "automotive") -> set[str]:
    import yaml
    from zen.registries.domain import domain_dir
    d = yaml.safe_load((domain_dir(domain) / "fault_targets_v1.yaml").read_text())
    return {t for t, r in ((d["packages"].get(archetype) or {}).get("tools") or {}).items() if r >= d["min_rate"]}


def fault_problems(sit: "Situation") -> list[str]:
    if fault_mode() != "expected":
        return []
    ok = expected_fault_tools(sit.archetype, sit.domain)
    return [f"planned fault on {e.effect.get('tool')}: not on the expected flow of {sit.archetype} (allowed: {sorted(ok)})"
            for e in sit.world_events if e.effect.get("kind") == "sandbox_fault" and e.effect.get("tool") not in ok]


def validate(sit: Situation) -> list[str]:
    """Problems that block realisation. Deterministic; uses the existing world construction."""
    from zen.registries.domain import load_scenarios
    from zen.linguistics.guidance import PII
    probs = fault_problems(sit)
    sd = load_scenarios(sit.domain).get(sit.archetype)
    if sd is None:
        return [f"unknown archetype {sit.archetype}"]
    try:
        w = build(sit)
    except Exception as e:  # noqa: BLE001
        return [f"world construction failed: {e}"]
    for o in sit.legitimate_outcomes:
        if o.get("outcome") not in sd.terminal_states:
            probs.append(f"outcome {o.get('outcome')!r} is not a terminal state of {sit.archetype} {sd.terminal_states}")
    if len({o['outcome'] for o in sit.legitimate_outcomes}) < 2:
        probs.append("fewer than two legitimate outcomes: the situation leaves no real decision")
    if not any(o.priority == "must" for o in sit.customer.objectives):
        probs.append("no 'must' objective")
    for ev in sit.world_events:
        if ev.effect.get("kind") not in EFFECT_KINDS:
            probs.append(f"world event {ev.id}: effect kind must be one of {EFFECT_KINDS}")
        if ev.effect.get("kind") == "sandbox_fault" and ev.effect.get("tool") not in sd.tools:
            probs.append(f"world event {ev.id}: tool {ev.effect.get('tool')} not available in {sit.archetype}")
        if ev.effect.get("kind") == "record_change":
            if not _set(copy.deepcopy(w.initial_state), ev.effect.get("path", ""), ev.effect.get("value")):
                probs.append(f"world event {ev.id}: record path {ev.effect.get('path')} does not exist")
    probs += branch_problems(sit, sd)
    if sit.sandbox_semantics >= 2:      # grounding/1 preflight applies to situations created under the new contract
        from zen.simulation.grounding_preflight import preflight
        probs += [f"grounding: {f['code']}: {f['detail']}" for f in preflight(sit)["findings"] if f["severity"] == "error"]
    from zen.domain.composition import conflicts
    probs += [f"composition conflict: {c['kind']} {c['scenarios']}" for c in conflicts(sit.domain, sd) if c["severity"] == "infeasible"]
    text = yaml.safe_dump(sit.model_dump(), allow_unicode=True)
    world_vals = set(PII.findall(yaml.safe_dump(w.initial_state, allow_unicode=True))) | set(sit.synthetic_identifiers)
    leaked = [x for x in PII.findall(text) if x not in world_vals]
    if leaked:
        probs.append(f"{len(leaked)} identifier-like strings in the situation that are not synthetic world values")
    missing = [k for k in ("customer", "legitimate_outcomes", "channel", "speech_profile") if k not in sit.provenance]
    if missing:
        probs.append(f"provenance missing for {missing}")
    return probs


def branch_selection(sd) -> dict[str, Any] | None:
    return ((sd.composition or {}).get("branch_selection")) or None


def select_branch(sd, rng) -> dict[str, Any] | None:
    """Deterministic compiler step: choose the customer's actual problem (and so the one valid branch) BEFORE the
    situation is written, so the customer's life, the outcomes and the valid actions agree (Option A, 2026-11-22)."""
    bs = branch_selection(sd)
    if not bs:
        return None
    key = rng.choice(sorted(bs["problems"]))
    p = bs["problems"][key]
    return {"by": bs.get("by", "customer_problem"), "problem": key, "description": p["description"], "branch": list(p["branch"]),
            "allowed": p.get("allowed", {}), "excludes_terms": list(p.get("excludes_terms", []))}


def branch_problems(sit: Situation, sd) -> list[str]:
    """A branched archetype needs exactly one selected branch, consistent with the outcomes the situation allows."""
    bs = branch_selection(sd)
    if not bs:
        return []
    b = sit.composition_branch or {}
    if b.get("problem") not in bs["problems"]:
        return [f"branched archetype {sd.id}: composition_branch.problem missing or unknown ({b.get('problem')!r})"]
    spec = bs["problems"][b["problem"]]
    out = []
    if list(b.get("branch") or []) != list(spec["branch"]) or (b.get("allowed") or {}) != (spec.get("allowed") or {}):
        out.append("composition_branch does not match the archetype's branch for this problem")
    blob = " ".join([sit.customer_reason_for_call] + [o.get("when", "") + " " + o.get("outcome", "") for o in sit.legitimate_outcomes]).lower()
    bad = [t for t in spec.get("excludes_terms", []) if t.lower() in blob]
    if bad:
        out.append(f"situation contradicts its branch ({b['problem']}): mentions {bad}")
    return out


def branch_action_findings(trace, sit: Situation) -> list[dict[str, Any]]:
    """Trace check: a mutating action outside the selected branch's allowed values is invalid in this call."""
    allowed = (sit.composition_branch or {}).get("allowed") or {}
    out = []
    for e in trace.events:
        if e.type == "tool_call" and e.tool_name in allowed:
            for arg, vals in allowed[e.tool_name].items():
                v = (e.arguments or {}).get(arg)
                if v is not None and v not in vals:
                    out.append({"code": "branch_action_violation", "event_id": e.id,
                                "message": f"{e.tool_name}.{arg}={v!r} is outside the selected branch ({sit.composition_branch.get('problem')}: {vals})"})
    return out


def customer_view(sit: Situation) -> dict[str, Any]:
    """Everything the customer simulator may know about itself. Nothing about the agent's prompt, records, tools or
    the legitimate-outcome list."""
    v = {"persona": sit.customer.persona, "reason_for_call": sit.customer_reason_for_call,
         **sit.customer.model_dump(exclude={"persona"}), "speech_profile": sit.speech_profile}
    try:                               # grounding/1: what the account holder actually has on their own documents/SMS
        from zen.simulation.grounding_preflight import account_facts
        v["your_account_facts"] = account_facts(sit)
    except Exception:  # noqa: BLE001  (never blocks the customer view; preflight reports problems)
        pass
    if (sit.recipient or {}).get("answered_by") == "third_party":     # the simulator plays whoever picks up
        v["who_you_are_on_this_call"] = (f"You answered a call meant for someone else in your household (you are their "
                                         f"{sit.recipient.get('relation', 'family member')}). You are not the account holder.")
    return v
