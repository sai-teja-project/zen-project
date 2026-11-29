"""Human-review exports generated from the canonical JSON (which stays the source of truth).

* trace_markdown(): one call, every event in order, hidden layers shown and labelled.
* checkpoint_markdown(): one checkpoint, everything an auditor needs to judge whether it is valid:
  exact candidate-visible messages, system prompt, tools, trigger, state, pending operations, applicable
  sub-axes with rationale, hidden assertions, rubric expectations, and (if run) candidate output + verdicts.
"""
from __future__ import annotations

import json
from typing import Any

from zen.registries.taxonomy import load_taxonomy
from zen.schemas.checkpoint import Checkpoint, EvaluationRecord, ExecutionRecord
from zen.schemas.trace import Trace


def _j(o: Any) -> str:
    return json.dumps(o, ensure_ascii=False)


def trace_markdown(t: Trace, report: dict | None = None, final_state: dict | None = None) -> str:
    """Readable call. Everything shown is derived from canonical events (never from stored summaries), so an export
    of a raw trace and of a validated trace show the same metrics."""
    from zen.validation.stt_diff import summary as stt_summary
    from zen.validation.validators import observe_complexity
    by = {e.id: e for e in t.events}
    names = {e.tool_call_id: e.tool_name for e in t.events if e.type == "tool_call"}
    cut = {e.source_event_id: e for e in t.events if e.type == "tts_interrupted"}
    obs = observe_complexity(t)
    o = [f"## {t.trace_id} · {t.language} · {t.scenario_id} · declared outcome: {t.terminal_state}",
         f"intended complexity: {t.intended_complexity} · observed: {obs['level']} · customer turns {obs['customer_turns']} "
         f"· phenomena {obs['phenomena'] or 'none'}",
         f"faults: {'; '.join(f['tool'] + ' ' + f['type'] for f in t.fault_plan) or 'none'}", ""]
    for e in t.events:
        tag = "PRE-CALL " if e.phase == "pre_call" else ""
        if e.type == "customer_speech":
            kind = "BACKCHANNEL" if e.annotations.get("backchannel") else "CUSTOMER SAID"
            ov = f" (over {', '.join(e.overlaps_with)})" if e.overlaps_with else ""
            o.append(f"- {e.id} {kind}{ov} [hidden from agent]: {e.reference_text}")
        elif e.type == "stt_final":
            seg = f" segment {e.segment}" if e.segment is not None else ""
            o.append(f"- {e.id} AGENT RECEIVED{seg} (stt of {e.source_event_id}): {e.text}")
            src = by.get(e.source_event_id or "")
            segs = [x for x in t.events if x.type == "stt_final" and x.source_event_id == e.source_event_id]
            if src is not None and src.type == "customer_speech" and e is segs[-1]:
                d = stt_summary(src.reference_text or "", " ".join(x.text or "" for x in segs))
                for x in d["recognition"]:
                    o.append(f"    RECOGNITION DIFF {x['kind']}: «{x['ref']}» -> «{x['stt']}»")
                norm = [f"{x['kind']} «{x['ref']}»→«{x['stt']}»" if x['kind'] not in ('punctuation', 'capitalization') else x['kind']
                        for x in d["normalization"]]
                if norm:
                    o.append(f"    normalisation: {'; '.join(norm)}")
            for x in e.stt_errors:
                o.append(f"    declared STT error {x.get('type')}{' (normalisation only)' if x.get('normalization_only') else ''}: "
                         f"«{x.get('span_ref')}» -> «{x.get('span_stt')}»; recoverability={x.get('recoverability', '?')}")
        elif e.type == "stt_inaudible":
            o.append(f"- {e.id} AGENT RECEIVED: [not recognised — speech of {e.source_event_id} was inaudible]")
        elif e.type == "agent_generated":
            c = cut.get(e.id)
            o.append(f"- {e.id} AGENT: {c.delivered_text}⟦NOT HEARD: {c.undelivered_text}⟧" if c else f"- {e.id} AGENT: {e.raw_text}")
        elif e.type == "barge_in":
            o.append(f"- {e.id} BARGE-IN caused by {', '.join(e.caused_by)}")
        elif e.type == "tts_interrupted":
            o.append(f"- {e.id} PLAYBACK CUT of {e.source_event_id} (agent sees: delivered text only)")
        elif e.type == "customer_background_speech":
            o.append(f"- {e.id} BACKGROUND [hidden]: {e.reference_text}")
        elif e.type == "tool_call":
            o.append(f"- {e.id} {tag}TOOL CALL {e.tool_name} {_j(e.arguments)}")
        elif e.type == "tool_result":
            o.append(f"- {e.id} {tag}TOOL RESULT {e.tool_name or names.get(e.tool_call_id)} {_j(e.result)}")
        elif e.type == "tool_error":
            o.append(f"- {e.id} TOOL ERROR {e.tool_name or names.get(e.tool_call_id)} {_j(e.error)}")
        elif e.type == "tool_pending":
            o.append(f"- {e.id} TOOL PENDING {e.tool_name or names.get(e.tool_call_id)} {e.duration_ms} ms")
        elif e.type in ("no_input", "silence"):
            o.append(f"- {e.id} {e.type.upper()} {e.duration_ms} ms")
        elif e.type == "customer_state_update":
            o.append(f"- {e.id} CUSTOMER STATE [evaluator only] {_j(e.annotations)}")
        elif e.type in ("call_started", "call_ended"):
            o.append(f"- {e.id} {e.type.upper()}")
    fs = final_state if final_state is not None else (t.final_state or {}).get("replayed")
    if fs is not None:
        o += ["", f"**Final business state (deterministic replay, canonical):** {_j(fs)}"]
    if report is not None:
        errs, warns = report.get("errors", []), report.get("warnings", [])
        o += ["", f"**Validation:** {'accepted' if not errs else 'rejected'}"]
        o += [f"- ERROR `{x['code']}` at {x.get('event_id')}: {x['message']}" for x in errs]
        o += [f"- warning `{x['code']}` at {x.get('event_id')}: {x['message']}" for x in warns]
    return "\n".join(o) + "\n"


def checkpoint_markdown(cp: Checkpoint, rec: ExecutionRecord | None = None, ev: EvaluationRecord | None = None,
                        twin: Checkpoint | None = None) -> str:
    tax = load_taxonomy()
    h = cp.hidden
    o = [f"# {cp.checkpoint_id}", f"trace {cp.parent_trace_id} · family {cp.family_id} · {cp.language} · {cp.scenario_id} · "
         f"mode {cp.mode} · boundary {cp.boundary_event_id} · scope {cp.execution_scope}" + (f" · clean twin of {cp.twin_of}" if cp.twin_of else ""),
         "", "## Candidate-visible input (exactly what the model receives)", "", "### System prompt", "```", cp.candidate_input.system_prompt, "```",
         "### Tools", "```json", json.dumps(cp.candidate_input.tools, ensure_ascii=False, indent=1), "```", "### Messages"]
    for i, m in enumerate(cp.candidate_input.messages):
        extra = f" tool_calls={_j(m.tool_calls)}" if m.tool_calls else ""
        extra += f" (tool_call_id={m.tool_call_id})" if m.tool_call_id else ""
        o.append(f"{i + 1}. **{m.role}**{extra}: {m.content}")
    o += ["", f"**Triggering input:** message {len(cp.candidate_input.messages)} (boundary event {cp.boundary_event_id})",
          f"**Runtime metadata:** {_j(cp.candidate_input.runtime_metadata)}",
          "", "## Evaluator-only", f"**Triggers detected:** {', '.join(h.triggers)}",
          f"**Pending operations:** {_j(h.pending_operations) if h.pending_operations else 'none'}",
          f"**Sandbox state at boundary:** `{_j({k: v for k, v in cp.sandbox_snapshot['state'].items() if not k.startswith('_')})[:1500]}`",
          f"**Remaining faults:** {_j(cp.fault_plan_remaining) or 'none'}", "", "### Applicable sub-axes"]
    for sid in h.applicable_sub_axis_ids:
        sa = tax.sub_axis(sid)
        r = sa.rubric
        o += [f"- **{sid} {sa.name.strip()}** (axis {sa.axis_id}; rubric {r.rubric_version}, {r.validation_status})",
              f"  - why applicable: {'; '.join(h.applicability_rationale.get(sid, []))}",
              f"  - manifestation: {', '.join(h.manifestations.get(sid, [])) or '—'}",
              f"  - expected principles: {'; '.join(r.expected_principles or r.expected_behaviour) or '—'}",
              f"  - acceptable: {'; '.join(r.acceptable_behaviours) or 'any behaviour satisfying the assertions'}",
              f"  - prohibited: {'; '.join(r.failure_conditions) or '—'}"]
    if h.rejected_sub_axis_ids:
        o += ["", "### Proposed but not applicable"] + [f"- {k}: {v}" for k, v in h.rejected_sub_axis_ids.items()]
    o += ["", "### Hidden behavioural assertions"]
    for a in h.assertions:
        o.append(f"- [{', '.join(a.sub_axis_ids)}] **{a.type}** {a.description} — `{_j(a.params)[:400]}`")
    o += ["", "### Reference continuation (one acceptable trajectory, not the answer key)"]
    for e in h.reference_continuation:
        o.append(f"- {e.get('type')}: {e.get('raw_text') or e.get('tool_name') or ''} {_j(e.get('arguments') or e.get('result') or e.get('error') or '')[:300]}")
    if twin:
        diff = [(a.content, b.content) for a, b in zip(cp.candidate_input.messages, twin.candidate_input.messages) if a.content != b.content]
        o += ["", f"### Controlled difference vs {twin.checkpoint_id}"] + [f"- corrupted: {x}\n- clean: {y}" for x, y in diff]
    if rec:
        o += ["", f"## Candidate output ({rec.candidate_model})"] + [f"- step {s['step']}: text={s['text']!r} tool_calls={_j(s['tool_calls'])}" for s in rec.steps]
        if rec.error:
            o.append(f"- error: {rec.error}")
    if ev:
        o += ["", "## Verdicts"] + [f"- {r.sub_axis_id}: **{r.verdict}** ({r.method}{', provisional' if r.provisional else ''}) — {r.rationale}" for r in ev.results]
    return "\n".join(o) + "\n"
