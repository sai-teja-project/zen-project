"""Frozen-checkpoint extraction from a validated reference trace.

Each checkpoint = standardized agent-visible prefix up to a decision boundary + sandbox snapshot at that
point + hidden (evaluator-only) reference continuation and assertions. The candidate payload is built only
from agent-visible events before the boundary, then checked for leakage.
"""
from __future__ import annotations

import json
from typing import Any

from zen.checkpoints.interface import INTERFACE_VERSION, render
from zen.evaluation.applicability import compute_triggers, decide, meaningful
from zen.generation.world import World
from zen.registries.domain import load_tools
from zen.registries.taxonomy import load_taxonomy
from zen.schemas.checkpoint import CandidateInput, Checkpoint, HiddenCheckpointData
from zen.schemas.trace import Event, Trace

INPUT_TYPES = ("stt_final", "no_input", "tool_result", "tool_error", "tool_pending", "tts_interrupted")


class LeakageError(AssertionError):
    pass


def decision_boundaries(trace: Trace) -> list[int]:
    """Index of the last agent-visible input before each agent action that follows new input."""
    out = []
    last_input = None
    for i, e in enumerate(trace.events):
        if e.agent_visible and e.type in INPUT_TYPES:
            last_input = i
        elif e.type in ("agent_generated", "tool_call"):
            if last_input is not None:
                out.append(last_input)
            last_input = None
    return out


def _continuation(trace: Trace, b: int) -> list[dict[str, Any]]:
    out = []
    for e in trace.events[b + 1:]:
        if e.agent_visible and e.type in ("stt_final", "no_input"):
            break
        out.append(e.model_dump(exclude_none=True))
    return out


def _snapshot(trace: Trace, world: World, b: int) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    sb = world.sandbox(trace.initial_state, trace.fault_plan)
    answered = {e.tool_call_id for e in trace.events[: b + 1] if e.type in ("tool_result", "tool_error")}
    for e in trace.events[: b + 1]:
        if e.type == "tool_call" and e.tool_call_id in answered:
            sb.execute(e.tool_name or "", e.arguments or {})
    snap = sb.snapshot()
    remaining = [f for f in snap["fault_plan"] if not f.get("_used")]
    return snap, remaining


def hidden_strings(trace: Trace, b: int, hidden: HiddenCheckpointData) -> list[str]:
    """Strings that must never appear in the candidate payload."""
    s: list[str] = []
    future = trace.events[b + 1:]
    for e in future:
        for t in (e.raw_text, e.text, e.reference_text, e.delivered_text):
            if t and len(t.strip()) >= 12:
                s.append(t.strip())
    for e in trace.events[: b + 1]:
        if e.type == "customer_speech":
            stt = next((x for x in trace.events if x.type == "stt_final" and x.source_event_id == e.id), None)
            if stt and stt.stt_errors and e.reference_text and e.reference_text.strip() != (stt.text or "").strip():
                s.append(e.reference_text.strip())
        if e.type == "customer_background_speech" and e.reference_text and len(e.reference_text) >= 12:
            s.append(e.reference_text.strip())
    s += [v for v in hidden.applicable_sub_axis_ids] + [m for ms in hidden.manifestations.values() for m in ms]
    s += [a.description for a in hidden.assertions if len(a.description) >= 12]
    return s


def _assembled_from_visible(h: str, trace: Trace, b: int) -> bool:
    """leak-guard/2 (2026-11-23): a short identifier-like hidden string (<= 3 tokens, contains a digit) that the agent can
    legitimately assemble from what it SAW up to the boundary (recognised speech, incl. a later correction, or tool results)
    is not hidden. Example: 'UP32EF2210' misrecognised, then corrected as 'नहीं, 2210'. Every letter run and digit run of it
    must be visible (digits may be spoken, also one at a time). Long prose is never exempted."""
    import re
    if len(h.split()) > 3 or not re.search(r"\d", h):
        return False
    from zen.simulation.author_contracts import _digit_seq
    from zen.validation.validators import composable
    # only what the agent RECEIVED: recognised speech and tool results. Never its own outputs (tool-call arguments, speech),
    # which would let an invented identifier prove itself.
    vis = " ".join((e.text or "") + " " + json.dumps(e.result or {}, ensure_ascii=False)
                   for e in trace.events[: b + 1] if e.agent_visible and e.type in ("stt_final", "tool_result"))
    if composable(h.lower(), vis.lower()):
        return True
    digits_heard = _digit_seq(vis)
    letters = [c for c in re.findall(r"[A-Za-z]+", h) if len(c) >= 2]
    runs = re.findall(r"\d{2,}", h)
    return bool(runs) and all(r in digits_heard for r in runs) and all(c.lower() in vis.lower() for c in letters)


def assert_no_leak(cp: Checkpoint, trace: Trace, b: int) -> None:
    blob = cp.candidate_input.model_dump_json()
    blob_u = json.loads(json.dumps(blob))  # normalise escapes
    public = cp.candidate_input.system_prompt + json.dumps(cp.candidate_input.tools, ensure_ascii=False)
    for h in hidden_strings(trace, b, cp.hidden):
        if h in public:  # already public by construction (e.g. an assertion phrase quoting a policy)
            continue
        # previously delivered/visible text may legitimately repeat later (e.g. same reply twice); only flag
        # strings that never occurred in the visible prefix
        visible_before = any(h in (e.text or "") or h in (e.raw_text or "") for e in trace.events[: b + 1] if e.agent_visible)
        if not visible_before and _assembled_from_visible(h, trace, b):
            continue
        if not visible_before and (h in blob_u or json.dumps(h, ensure_ascii=False)[1:-1] in blob):
            raise LeakageError(f"{cp.checkpoint_id}: hidden content leaked into candidate input: {h[:60]!r}")
    for key in ("reference_text", "evaluator", "variant_ids", "sub_axis_ids", "manifestations", "assertion", "stt_errors", "undelivered_text"):
        if f'"{key}"' in blob:
            raise LeakageError(f"{cp.checkpoint_id}: evaluator field '{key}' present in candidate input")


def extract(trace: Trace, world: World, *, make_twins: bool = True, opportunity_only: bool = False) -> tuple[list[Checkpoint], list[dict[str, Any]]]:
    """Returns (checkpoints, boundary_log). boundary_log records every boundary, kept or not, with reasons.
    opportunity_only=True (engine export / measurement gate, 2026-11-19): keep only boundaries that carry a verified
    opportunity. Without it, runtime triggers (e.g. an interruption) create checkpoints with default assertions that
    were never discovered or mutation-tested; they leaked into exports labelled auto_qualified."""
    tools = load_tools(trace.domain)
    tool_schemas = [tools[t].json_schema() for t in trace.tools]
    tax = load_taxonomy()
    opps = {o.boundary_event_id: o for o in trace.opportunities}
    cps: list[Checkpoint] = []
    log: list[dict[str, Any]] = []
    used_opps: set[str] = set()
    for b in decision_boundaries(trace):
        be = trace.events[b]
        opp = opps.get(be.id)
        if opp:
            used_opps.add(opp.id)
        trig = compute_triggers(trace, b)
        dec = decide(trace, b, opp, trig)
        entry = {"boundary_event_id": be.id, "opportunity": opp.id if opp else None, "triggers": sorted(trig),
                 "applicable": dec.applicable, "rejected": dec.rejected, "unsupported": dec.unsupported}
        if not meaningful(dec, opp) or (opportunity_only and opp is None):
            entry["kept"] = False
            log.append(entry)
            continue
        entry["kept"] = True
        log.append(entry)
        cp = _build(trace, world, b, dec, opp, tool_schemas, sum(1 for c in cps if not c.twin_of) + 1, tax, trig)
        assert_no_leak(cp, trace, b)
        cps.append(cp)
        if make_twins and any(t.startswith("stt_error_at_input:") for t in trig):
            twin = _clean_twin(trace, world, b, cp, tool_schemas, tax)
            if twin:
                cps.append(twin)
    for o in trace.opportunities:
        if o.id not in used_opps:
            log.append({"boundary_event_id": o.boundary_event_id, "opportunity": o.id, "kept": False,
                        "rejected": {v: "boundary is not an agent decision point" for v in o.sub_axis_ids}})
    return cps, log


def _build(trace: Trace, world: World, b: int, dec, opp, tool_schemas, n: int, tax, trig) -> Checkpoint:
    prefix = trace.events[: b + 1]
    snap, remaining = _snapshot(trace, world, b)
    hidden = HiddenCheckpointData(
        reference_continuation=_continuation(trace, b), assertions=dec.assertions,
        applicable_sub_axis_ids=dec.applicable, proposed_sub_axis_ids=list(opp.sub_axis_ids) if opp else [],
        rejected_sub_axis_ids={**dec.rejected, **{k: "UNSUPPORTED: " + v for k, v in dec.unsupported.items()}},
        applicability_rationale=dec.rationale, manifestations=dec.manifestations,
        pending_operations=_pending(trace, b),
        evidence_event_ids=sorted(set((opp.evidence_event_ids if opp else []) + [trace.events[b].id])),
        triggers=sorted(trig), language=trace.language,
        rubric_versions={v: tax.sub_axis(v).rubric.rubric_version for v in dec.applicable},
    )
    ci = CandidateInput(system_prompt=trace.agent_system_prompt, messages=render(prefix), tools=tool_schemas,
                        runtime_metadata={"call_direction": world.scenario.direction, "locale": trace.language},
                        interface_version=INTERFACE_VERSION)
    return Checkpoint(
        checkpoint_id=f"{trace.trace_id}-CP{n:02d}", parent_trace_id=trace.trace_id, family_id=trace.family_id,
        scenario_id=trace.scenario_id, domain=trace.domain, language=trace.language, mode=trace.mode,
        strategy=trace.strategy, boundary_event_id=trace.events[b].id, execution_scope=dec.scope,
        max_rollout_steps=opp.max_rollout_steps if opp else 3, candidate_input=ci, sandbox_snapshot=snap,
        fault_plan_remaining=remaining, hidden=hidden,
    )


def _pending(trace: Trace, b: int) -> list[dict[str, Any]]:
    """Tool operations started but not resolved by the boundary (visible to the agent as pending)."""
    prefix = trace.events[: b + 1]
    done = {e.tool_call_id for e in prefix if e.type in ("tool_result", "tool_error")}
    return [{"tool_call_id": e.tool_call_id, "tool": e.tool_name, "arguments": e.arguments}
            for e in prefix if e.type == "tool_call" and e.tool_call_id not in done]


def _clean_twin(trace: Trace, world: World, b: int, cp: Checkpoint, tool_schemas, tax) -> Checkpoint | None:
    """Counterfactual: same frozen history, but the corrupted current transcript replaced by what was said.
    Valid because nothing after the boundary is reused. Applicability is re-decided on the clean history."""
    events = [e.model_copy(deep=True) for e in trace.events]
    last_action = max((i for i, e in enumerate(events[: b + 1]) if e.type in ("agent_generated", "tool_call")), default=-1)
    changed = False
    for e in events[last_action + 1: b + 1]:
        if e.type == "stt_final" and e.stt_errors:
            src = next(x for x in trace.events if x.id == e.source_event_id)
            e.text, e.stt_errors, changed = src.reference_text, [], True
    if not changed:
        return None
    clean = trace.model_copy(update={"events": events})
    opp = next((o for o in trace.opportunities if o.boundary_event_id == trace.events[b].id), None)
    trig = compute_triggers(clean, b)
    dec = decide(clean, b, opp, trig)
    if not dec.applicable:
        return None
    twin = _build(clean, world, b, dec, opp, tool_schemas, 0, tax, trig)
    return twin.model_copy(update={"checkpoint_id": cp.checkpoint_id + "-CLEAN", "twin_of": cp.checkpoint_id,
                                   "strategy": "counterfactual_twin"})
