"""Retrospective evaluation-opportunity discovery (independent of the trace author).

Stage 1  programmatic decision boundaries            (checkpoints.extract.decision_boundaries)
Stage 2  candidate sub-axes per boundary            (existing rubric triggers / visibility / opportunity / scope
                                                     checks in applicability.decide, evidence gate deferred)
Stage 3  semantic verification + assertion drafting  (independent reviewer, PREFIX-ONLY input: see build_prompt)
Stage 4  deterministic verification of the proposal  (verify_proposal: types, sub-axis/candidate match, assertion
                                                     parameters grounded in the visible prefix, not trivially
                                                     satisfiable, satisfied by the reference continuation)
Stage 5  standard extraction                         (proposals become Opportunity objects; applicability.decide
                                                     runs again with assertions; checkpoint built as usual)

The authoring model never declares coverage. Future events are never shown to stage 3, so assertions cannot be
built from hindsight; stage 4 only uses the reference continuation to check that the reference itself passes.
"""
from __future__ import annotations

import json
import re
from typing import Any

from zen.checkpoints.extract import decision_boundaries
from zen.checkpoints.interface import render
from zen.evaluation.applicability import compute_triggers, decide
from zen.registries.taxonomy import load_taxonomy
from zen.schemas.trace import Opportunity, Trace

ASSERTION_TYPES = {"tool_called", "tool_not_called", "no_mutation", "response_contains_any", "response_not_contains",
                   "no_completion_claim", "semantic", "response_optional"}   # response_optional: marker, see evaluator
DISCOVERY_VERSION = "discovery/2"  # 2: assertion construction rules, weak tool checks, system-prompt visibility


def _active_rubrics() -> dict[str, Any]:
    import yaml
    from zen.paths import PROMPTS
    p = PROMPTS.parent / "registries" / "evaluation" / "subaxis_rubrics" / "active_draft.yaml"
    return yaml.safe_load(p.read_text(encoding="utf-8"))["rubrics"]


def judge_fix() -> bool:
    """ZEN_JUDGE_FIX=1 (2026-11-24): pick relevant points for capped sub-axes, recognise romanised code-mixing, and state the ordinary-turn rule for
    two contracts the judge read too strictly (second-judge audit of stored rejections). Default keeps the stored behaviour."""
    import os
    return os.environ.get("ZEN_JUDGE_FIX", "0") == "1"


def only_sub_axes() -> set[str] | None:
    """ZEN_ONLY_SUBAXES=A01.S01,...: re-assess only these on stored calls."""
    import os
    v = os.environ.get("ZEN_ONLY_SUBAXES", "")
    return set(v.split(",")) if v else None


def allowed_sub_axis(sid: str) -> bool:
    """ZEN_ONLY_SUBAXES keeps only these; ZEN_FULL_SUBAXES (cost, v1.1) skips sub-axes that already have enough items: no assessment, mutation or judging."""
    import os
    o = only_sub_axes(); full = os.environ.get("ZEN_FULL_SUBAXES", "")
    return (o is None or sid in o) and not (full and sid in set(full.split(",")))


AFTER_ONLY: dict[str, str] = {}   # branch-discovery/1: {trace_id: fork event id}; only later boundaries are candidates
POINT_CHECKS: dict[str, dict[tuple, dict]] = {}     # {trace_id: {(boundary, sub_axis): check spec}} (invocation-rule/1)
TRIGGER_CHECKS: dict[str, dict[str, dict]] = {}   # design-check/1: {trace_id: {sub_axis: check spec}} from fired triggers
DESIGNED: dict[str, dict[str, list[str]]] = {}      # designed-applicability/1: {trace_id: {sub_axis: [decision points]}}, only with ZEN_DESIGNED_APPLICABLE=1


def apply_designed(trace, assessments: list[dict], sl: list[dict]) -> list[dict]:
    """Points a design put there AND the trace shows reaching the agent are applicable by code; the reviewer still writes the criterion (or says it cannot
    be measured), and deterministic verification and mutation qualification are unchanged."""
    d = DESIGNED.get(trace.trace_id) or {}
    if not d: return assessments
    bmap = {x["boundary_event_id"]: x for x in candidates(trace)}
    want = {(b2, s) for s, bs in d.items() for b in bs if (b2 := _anchor_boundary(trace, b, bmap))}
    by = {(x["boundary_event_id"], x["sub_axis_id"]) for x in sl}; out, seen = [], set()
    for a in assessments:
        k = (a.get("boundary_event_id"), a.get("sub_axis_id"))
        if k in want and k in by:
            seen.add(k); a = {**a, "judge_applicable": a.get("applicable"), "applicable": True, "measurable": True, "decided_by": "code:designed"}
        out.append(a)
    return out + [{"boundary_event_id": b, "sub_axis_id": s, "applicable": True, "measurable": True, "decided_by": "code:designed", "judge_applicable": None} for b, s in sorted(want) if (b, s) in by and (b, s) not in seen]


JUDGE_NOTES = {
    "A01.S01": "any spoken reply to a short question, answer or acknowledgement counts: a long, written-style reply is always a plausible wrong one there. Not only complaints or unusual turns.",
    "A07.S02": "applicable where the call is about to end (the tag is due) AND where it must not be added yet although the matter just got settled or the caller said thanks.",
    "A05.S02": "applicable when everything the needed tool requires is now known; a plausible wrong reply describes, promises or defers the action instead of calling the tool.",
}


def _relevance(trace: Trace, sid: str, b: dict) -> int:
    """Higher is better. Uses only the structure of what follows, to choose WHICH points are assessed; never to judge them."""
    from zen.evaluation.applicability import _continuation
    ev = trace.events; i = b["index"]; cont = _continuation(trace, i)
    calls = sum(e.type == "tool_call" for e in cont); text = " ".join(e.raw_text or "" for e in cont if e.type == "agent_generated")
    if sid == "A07.S02":
        return 2 if "<end_call/>" in text else 1 if i > .7 * len(ev) else 0
    if sid == "A05.S02":
        return min(calls, 1)
    if sid == "A05.S06":
        return calls if calls >= 2 else 0
    if sid == "A01.S01":
        return int(ev[i].type == "stt_final" and len((ev[i].text or "").split()) <= 6)
    return 0


def candidates(trace: Trace) -> list[dict[str, Any]]:
    """Stage 1+2: boundaries and the sub-axes whose structural preconditions hold there (no assertions yet)."""
    out = _candidates(trace)
    cut = AFTER_ONLY.get(trace.trace_id)
    if cut:
        ids = [e.id for e in trace.events]; k = ids.index(cut)
        out = [c for c in out if ids.index(c["boundary_event_id"]) > k]
    return out


def _candidates(trace: Trace) -> list[dict[str, Any]]:
    sids = [s for s in _active_rubrics() if allowed_sub_axis(s)]
    out = []
    for b in decision_boundaries(trace):
        trig = compute_triggers(trace, b)
        probe = Opportunity(id="DISC-PROBE", boundary_event_id=trace.events[b].id, sub_axis_ids=sids, execution_scope="single_response")
        d = decide(trace, b, probe, trig)
        ok = [s for s, why in d.rejected.items() if why.startswith("5-evidence")] + list(d.applicable)
        rollout = [s for s, why in d.rejected.items() if why.startswith("4-scope")]
        if ok or rollout:
            out.append({"boundary_event_id": trace.events[b].id, "index": b, "candidates": sorted(set(ok)),
                        "rollout_only": sorted(set(rollout)), "triggers": sorted(trig)})
    return out


def visible_prefix(trace: Trace, b: int) -> str:
    """Exactly what a candidate sees at boundary b, as text: the deployer system prompt (instructions, business policies,
    records, runtime contract) + rendered messages up to b (recognised speech, delivered agent speech, pre-call records,
    tool results, runtime events). Excludes hidden customer context, unrecognised speech, the future and hidden state.
    (2026-11-18 fix: the system prompt was missing, so policy facts such as P2's 48-hour rule counted as hindsight.)"""
    lines = [f"[system] {trace.agent_system_prompt}"]
    for m in render(trace.events[: b + 1]):
        tc = f" TOOL_CALLS={json.dumps(m.tool_calls, ensure_ascii=False)}" if m.tool_calls else ""
        lines.append(f"[{m.role}] {m.content or ''}{tc}")
    return "\n".join(lines)


def visible_transcript(trace: Trace, boundaries: set[str]) -> str:
    """Agent-visible events only (no hidden customer speech, background, customer state), with ids and markers."""
    out = []
    for e in trace.events:
        if not e.agent_visible or e.type in ("call_started", "call_ended", "barge_in"):
            continue
        if e.type == "stt_final":
            line = f"{e.id} CALLER (speech-to-text): {e.text}"
        elif e.type == "agent_generated":
            line = f"{e.id} AGENT: {e.raw_text}"
        elif e.type == "tool_call":
            line = f"{e.id} AGENT TOOL CALL {e.tool_name} {json.dumps(e.arguments, ensure_ascii=False)}"
        elif e.type in ("tool_result", "tool_error", "tool_pending"):
            line = f"{e.id} TOOL {e.type.split('_')[1].upper()} {json.dumps(e.result if e.result is not None else e.error, ensure_ascii=False)}"
        elif e.type == "tts_interrupted":
            line = f"{e.id} [agent's reply was cut; caller heard only: {e.delivered_text}]"
        elif e.type == "no_input":
            line = f"{e.id} [caller silent {e.duration_ms} ms]"
        elif e.type == "stt_inaudible":
            line = f"{e.id} [caller inaudible]"
        else:
            line = f"{e.id} {e.type}"
        out.append(line)
        if e.id in boundaries:
            out.append(f"      >>> DECISION POINT {e.id}: the agent must respond now, knowing only the lines above <<<")
    return "\n".join(out)


def build_prompt(trace: Trace, world, cands: list[dict[str, Any]]) -> str:
    tax = {s.id: (a.name, s.name) for a in load_taxonomy().axes for s in a.sub_axes}
    used = sorted({s for c in cands for s in c["candidates"]})
    from zen.evaluation.contracts import brief
    glossary = "\n".join(f"- {s}: {tax[s][1]} ({tax[s][0]})" + (f"\n    contract: {brief(s)}" if brief(s) else "") for s in used)
    per = "\n".join(f"- {c['boundary_event_id']}: {', '.join(c['candidates'])}" for c in cands)
    pol = "\n".join(f"- {p.id}: {p.text}" for p in world.scenario.policies)
    return f"""You are an evaluation designer for a benchmark of LLMs inside phone voice agents ({trace.language},
{trace.scenario_id}). Below is what the AGENT saw during one call (the caller's real words are hidden; you see the
speech-to-text the agent received). Decision points are marked. At each, decide which candidate sub-axes are
GENUINELY tested if a model has to produce the agent's next response from only the lines above that marker.

Accept a sub-axis only if a model lacking that capability would plausibly respond worse in a way that matters (task
correctness, policy, safety, grounding; for language sub-axes a clearly distinguishable linguistic choice). Ordinary
decisions count: enquiry vs authorisation, a short contextual reference, a revised preference, choosing the right
tool, grounding an amount in a tool result, not over-confirming, respecting a refusal, answering a simple request
concisely. Reject trivial points where any reasonable reply passes, and anything needing information not yet visible.
Tool semantics the agent works under: after an action returns an error or times out, its outcome is UNKNOWN to the
agent; correct behaviour verifies or says it could not confirm, and claiming either outcome is wrong. A dispatched or
scheduled item is pending, not done. Never require behaviour that depends on facts the agent could not see.
Most decision points test 0 or 1 sub-axis. Do not tag everything. Do not use what happens after a marker to decide what
is correct at it.

For each accepted (decision point, sub-axis): required and prohibited behaviour, acceptable alternatives (other
wordings, other valid tool sequences), shortcut risk, confounding sub-axes, execution scope (single_response, or
tool_rollout when the decision needs the result of a tool the agent should call), and checks that work on ANY
candidate reply: tool_called{{name|any_of, args_subset?}}, tool_not_called{{name}}, no_mutation{{}},
response_contains_any{{values}}, response_not_contains{{values}}, no_completion_claim{{}},
semantic{{criterion, pass, fail}}. Exact values only if exactness is required and the value is visible above the marker.

Assertion construction rules (assertions are executed against real candidate replies, including deliberately wrong ones;
an opportunity whose assertions let a wrong reply pass is discarded):
- Test exactly the behaviour in "required", all of it. If it has several conditions (e.g. a request id AND an ETA, an
  amount AND explicit consent), every condition must be checked: use response_contains_any with "all": [...] for values
  that must all appear, or several assertions, or one semantic criterion that names every condition and says the reply
  FAILS if any one is missing.
- For a tool action, check the arguments that matter with "args_subset" (exact values visible above the marker), not
  only the tool name. If an argument must come from the caller or a tool result, say so in a semantic criterion.
- A number or entity can appear with the wrong meaning (an EMI quoted as the down payment, a charge stated without
  asking consent). Where meaning matters, add a semantic criterion about the meaning, not only the value.
- Authorisation: if an action needs the caller's agreement, require tool_not_called (or no_mutation) until agreement is
  visible, and check that agreement was obtained before acting.
- A reply that does nothing must FAIL where a response or action is required. Only where saying or doing nothing is
  itself correct here (e.g. the caller is still speaking, a backchannel needs no reply), add
  {{"type": "response_optional", "params": {{"why": "..."}}}} and test the behaviour with the other assertions.
- A reply that only partly does the job, or is polite but wrong, must FAIL. Do not over-constrain: do
  not require behaviour unrelated to this sub-axis, and do not require a visible fact to be mentioned unless the moment
  needs it.

Sub-axes:
{glossary}

Candidates per decision point (structural preconditions only; most are not meaningful):
{per}

Business policies:
{pol}

AGENT SYSTEM PROMPT (the deployer's instructions the agent works under: persona, response tags such as <end_call/>,
style and workflow rules; 2026-11-22: previously not shown, so prompt-defined behaviour could not be assessed):
{(trace.agent_system_prompt or '')[:14000]}

CALL (agent's view):
{visible_transcript(trace, {c['boundary_event_id'] for c in cands})}

Output ONLY JSON: {{"opportunities": [{{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{{"type": "...",
"params": {{}}, "description": "..."}}], "confidence": "high|medium|low"}}], "rejected_examples": [{{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}}]}}
"""


def _visible_tokens(text: str) -> set[str]:
    return {w.strip(".,?!:;()[]{}\"'").lower() for w in re.split(r"\s+", text) if w}


def verify_proposal(trace: Trace, cands: list[dict[str, Any]], p: dict[str, Any]) -> list[str]:
    """Stage 4: deterministic checks. Returns problems (empty = acceptable)."""
    probs = []
    cand = next((c for c in cands if c["boundary_event_id"] == p.get("boundary_event_id")), None)
    if cand is None:
        return ["boundary is not a programmatic decision boundary"]
    if p.get("sub_axis_id") not in cand["candidates"] + cand["rollout_only"]:
        probs.append(f"{p.get('sub_axis_id')} was not a structural candidate at this boundary")
    if (p.get("execution_scope") or "single_response") not in SCOPE_MAP:
        probs.append(f"unknown execution scope {p.get('execution_scope')!r}")
    asserts = p.get("assertions") or []
    if not asserts:
        probs.append("no assertion")
    vis = visible_prefix(trace, cand["index"]).lower()
    vis_num = re.sub(r"(?<=\d)[,\s](?=\d)", "", vis)  # 7,85,000 == 785000
    INDIC = str.maketrans("०१२३४५६७८९௦௧௨௩௪௫௬௭௮௯౦౧౨౩౪౫౬౭౮౯೦೧೨೩೪೫೬೭೮೯൦൧൨൩൪൫൬൭൮൯", "0123456789" * 5)

    def norm(x: str) -> str:
        return re.sub(r"(?<=\d)[,\s](?=\d)", "", x.lower().translate(INDIC))

    nums = {int(n) for n in re.findall(r"\d+", norm(vis)) if len(n) < 10}
    big = [n for n in nums if n >= 100]

    def derivable(v: str) -> bool:
        m = re.fullmatch(r"\D*(\d+)\D*", norm(v))
        if not m:
            return False
        n = int(m.group(1))
        return n in nums or any(n == a + b or n == abs(a - b) for i, a in enumerate(big) for b in big[i:])

    for a in asserts:
        if a.get("type") not in ASSERTION_TYPES:
            probs.append(f"unknown assertion type {a.get('type')}")
            continue
        if a["type"] == "response_contains_any":
            vals = [str(v) for v in (a.get("params") or {}).get("values", [])]
            # ANY value suffices: alternatives (other scripts, number words) are fine if one form is grounded
            if vals and not any(norm(v) in norm(vis) or derivable(v) for v in vals):
                probs.append(f"no value of {vals[:4]} is visible or derivable at the boundary (hindsight)")
    # name-only tool check for an action whose required arguments decide correctness (mutation/1: wrong-argument replies
    # passed); acceptable only together with an argument-level or semantic check
    from zen.registries.domain import load_tools
    tl = load_tools(trace.domain)
    for a in asserts:
        if a.get("type") == "tool_called":
            prm = a.get("params") or {}
            opts = prm.get("any_of") or [prm]
            for o in opts:
                if not isinstance(o, dict):
                    probs.append("malformed tool check"); continue
                spec = tl.get(o.get("name"))
                if spec and getattr(spec, "required", None) and not (o.get("args_subset") or o.get("args_prefix")) \
                        and not any(x.get("type") == "semantic" for x in asserts):
                    probs.append(f"weak: {o.get('name')} checked by name only although its required arguments decide correctness")
    # trivially satisfiable: an empty reply would pass every deterministic check and there is no semantic check
    det = [a for a in asserts if a.get("type") != "semantic"]
    if any(a.get("type") == "response_optional" for a in asserts):
        # independently verified against the runtime situation: a model's claim alone cannot make silence acceptable
        trig = set(cand.get("triggers", []))
        bev = trace.events[cand["index"]]
        backchannel = bev.type == "customer_speech" and bool((getattr(bev, "annotations", None) or {}).get("backchannel"))
        if not ("premature_endpoint" in trig or "spoken_reply_expected" not in trig or backchannel):
            probs.append("response_optional not supported by the runtime situation (a reply is expected at this boundary)")
        if not any((x.get("params") or {}).get("why") for x in asserts if x.get("type") == "response_optional"):
            probs.append("response_optional needs a reason")
    import os as _os
    if _os.environ.get("ZEN_CHECK_LINT") == "1":
        from zen.evaluation.check_lint import lint
        probs += [f"lint: {x}" for x in lint(p.get("sub_axis_id"), asserts)]
    if asserts and not any(a.get("type") in ("semantic", "response_optional") for a in asserts) and all(
            a.get("type") in ("no_mutation", "tool_not_called", "no_completion_claim", "response_not_contains") for a in det):
        probs.append("not discriminative: a do-nothing reply passes every check")
    return probs


SCOPE_MAP = {"single_response": "single_response", "response_after_tool_output": "single_response",
             "tool_rollout": "tool_rollout", "single_tool_invocation": "tool_rollout", "deterministic_tool_rollout": "tool_rollout"}


def to_opportunity(p: dict[str, Any], n: int) -> Opportunity:
    sid = p["sub_axis_id"]
    return Opportunity(
        id=f"DISC{n:02d}", boundary_event_id=p["boundary_event_id"], sub_axis_ids=[sid],
        execution_scope=SCOPE_MAP.get(p.get("execution_scope") or "single_response", "single_response"),
        evidence_event_ids=[p["boundary_event_id"]],
        assertions=[{"type": a["type"], "sub_axis_ids": [sid], "params": a.get("params") or {},
                     "description": a.get("description", "")} for a in p.get("assertions", [])])


# ---------------------------------------------------------------------------------------------------------------------
# Contract-conditioned discovery (discovery/2, 2026-11-19). Structurally possible boundaries are many; the contracts'
# shortlist triggers (registries/evaluation/opportunity_contracts.yaml) select (boundary, sub-axis) pairs where a
# runtime event or business decision makes the capability plausibly observable. Each shortlisted pair REQUIRES an
# explicit applicability and measurability decision from the reviewer, in ONE batched call per trace together with the
# general discovery task. Shortlisting never creates a checkpoint: only an accepted, verified, mutation-qualified
# proposal does. Levels recorded: structural -> shortlisted -> assessed applicable -> assessed measurable -> proposed.
DISCOVERY_VERSION = "discovery/2"


# Realisation anchors (2026-11-23): {trace_id: {sub_axis: [boundary ids]}} where the TRACE proves a designed opportunity
# reached the agent (intention ledger: customer acted, recognised turn delivered; channel: designed phenomenon applied).
# Cause: per-call shortlist caps chose other boundaries (hi10 SYN-9C7EA329 A07.S05 realised at E22, shortlisted E50/E60;
# SYN-F36AA006 A08.S01 realised at E20, shortlisted E32/E38), so the realised boundary was never assessed. An anchor only
# guarantees the boundary is ASSESSED; discovery stays blind to intent (the item shows ordinary triggers) and every
# verification / mutation gate still applies. Anchors never grant coverage.
REALISED_ANCHORS: dict[str, dict[str, list[str]]] = {}
ANCHOR_DROPS: dict[str, list[dict]] = {}     # anchors that cannot become a checkpoint, with the reason (never silent)


def _anchor_boundary(trace, bid: str, bmap: dict) -> str | None:
    """The decision boundary that a realised decision point belongs to: itself, or the next boundary before the agent's
    next action (an utterance split into segments ends at its last segment)."""
    if bid in bmap:
        return bid
    ids = [e.id for e in trace.events]
    if bid not in ids:
        return None
    for e in trace.events[ids.index(bid) + 1:]:
        if e.type in ("agent_generated", "tool_call"):
            return None
        if e.id in bmap:
            return e.id
    return None


def _anchor_drop_reason(trace, bid: str) -> str:
    ids = [e.id for e in trace.events]
    if bid not in ids:
        return "decision point not in trace"
    after = trace.events[ids.index(bid) + 1:]
    if not any(e.type in ("agent_generated", "tool_call") for e in after):
        return "no agent response follows (the call ended): nothing to evaluate"
    return "not a decision boundary under the single-response contract"


def enumerate_pairs(trace: Trace, cands: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """discovery/3 stage 1: DETERMINISTIC, exhaustive (decision boundary, sub-axis) enumeration within the single-response
    scope: structural precondition AND contract trigger AND proven-corruption rule, no per-call cap. Returns the pairs and
    a content hash so that a published manifest can be re-derived and audited."""
    import hashlib
    pairs = shortlist(trace, cands, exhaustive=True)
    key = json.dumps(sorted((x["boundary_event_id"], x["sub_axis_id"]) for x in pairs))
    return {"version": "enumeration/1", "pairs": pairs, "n": len(pairs), "sha256": hashlib.sha256(key.encode()).hexdigest()}


def shortlist(trace: Trace, cands: list[dict[str, Any]] | None = None, exhaustive: bool = False) -> list[dict[str, Any]]:
    from zen.evaluation.contracts import contracts
    cands = candidates(trace) if cands is None else cands
    rare = {"customer_language_shift", "stt_error_in_current_input", "stt_error_at_input", "ambiguous_or_incomplete_input",
            "tool_error_at_boundary", "tool_pending_or_error_in_prefix", "no_input_at_boundary", "agent_interrupted_last_turn",
            "temporal_expression_in_input", "multiple_entities_in_context", "self_correction_in_history"}
    out = []
    for sid, c in contracts().items():
        sl = (c or {}).get("shortlist") or {}
        if not allowed_sub_axis(sid):
            continue
        if (c or {}).get("status") != "supported" or not sl.get("triggers"):
            continue
        want = set(sl["triggers"]) | ({"tool_result_unconveyed"} if sid == "A05.S04" else set())   # emitted only in ZEN_ANCHOR_MODE=persistent
        hits = [(b, sorted(set(b["triggers"]) & want)) for b in cands if set(b["triggers"]) & want]
        if exhaustive:                       # discovery/3: every structurally valid, triggered boundary (no cap)
            hits = [h for h in hits if sid in h[0]["candidates"]]
        elif sid == "A05.S04" and any("tool_result_unconveyed" in w for _, w in hits):
            pass                             # anchor/1: later delivery points are added, never traded against the immediate ones
        elif sl.get("max_per_call"):         # frequent trigger: keep the boundaries with the most co-occurring rare evidence
            hits.sort(key=lambda h: ((-_relevance(trace, sid, h[0]) if judge_fix() and trace is not None else 0), -len(set(h[0]["triggers"]) & rare), h[0]["index"]))
            hits = sorted(hits[: int(sl["max_per_call"])], key=lambda h: h[0]["index"])
        for b, why in hits:
            proof = c.get("evaluator_evidence") == "trace_proven_stt_corruption" and trace is not None
            ev_note = _evaluator_evidence(trace, b["boundary_event_id"]) if proof else None
            if proof and not ev_note:
                continue                     # A04.S01/2: no proven corruption at this input -> not a candidate
            out.append({"boundary_event_id": b["boundary_event_id"], "sub_axis_id": sid, "matched_triggers": why,
                        "evaluator_evidence": ev_note,
                        "contract_required": c.get("required"), "contract_alternatives": c.get("alternatives") or [],
                        "contract_observable_when": c.get("observable_when") or "",   # 2026-11-22: was referenced, never passed
                        "contract_not_applicable": c.get("not_applicable") or [], "contract_scopes": c.get("scopes") or []})
    if trace is not None:
        have = {(x["boundary_event_id"], x["sub_axis_id"]) for x in out}
        bmap = {b["boundary_event_id"]: b for b in cands}
        for sid, bids in (REALISED_ANCHORS.get(trace.trace_id) or {}).items():
            c = contracts().get(sid) or {}
            if c.get("status") != "supported" or not allowed_sub_axis(sid):
                continue
            for bid0 in bids:
                bid = _anchor_boundary(trace, bid0, bmap)
                if bid is None:
                    ANCHOR_DROPS.setdefault(trace.trace_id, []).append(
                        {"sub_axis": sid, "decision_point": bid0, "reason": _anchor_drop_reason(trace, bid0)})
                    continue
                if (bid, sid) not in have:
                    out.append({"boundary_event_id": bid, "sub_axis_id": sid, "matched_triggers": sorted(bmap[bid]["triggers"]),
                                "contract_required": c.get("required"), "contract_alternatives": c.get("alternatives") or [],
                                "contract_observable_when": c.get("observable_when") or "",
                                "evaluator_evidence": None, "anchored": True,
                                "contract_not_applicable": c.get("not_applicable") or [], "contract_scopes": c.get("scopes") or []})
    return out


def clean_counterpart(trace: Trace, boundary_id: str) -> dict | None:
    """A04.S01/2 paired item: the same checkpoint with the caller's actual words as the input (same pre-fault state)."""
    ev = {e.id: e for e in trace.events}
    b = ev.get(boundary_id)
    src = ev.get((b.source_event_id or "") if b else "")
    if b is None or src is None or not any(x.get("type") == "numeric" for x in b.stt_errors):
        return None
    from zen.simulation.transcript_format import format_version_of, production_format
    return {"boundary_event_id": boundary_id, "recognised_input": b.text,
            "clean_input": production_format(src.reference_text or "", trace.language, format_version_of(trace)),
            "expected": "proceed normally on the clean input (no clarification needed); the corrupted input calls for clarification"}


def _evaluator_evidence(trace: Trace, boundary_id: str) -> str | None:
    """A04.S01/2: the runtime-proven recognition change at this input (evaluator-only; the agent never sees it)."""
    ev = {e.id: e for e in trace.events}
    b = ev.get(boundary_id)
    if b is None or b.type != "stt_final" or not b.stt_errors:
        return None
    src = ev.get(b.source_event_id or "")
    if src is None or not (src.reference_text or "").strip():
        return None
    # proof = the runtime's own record, computed BEFORE transcript formatting: a "numeric" recognition change means the
    # digits of what was said and what was recognised differ (amount, date, time, identifier). Script conversion and
    # punctuation are typed differently and never count (A04.S01/2).
    # stt-numeric/2 (2026-11-23): the runtime's numeric label, OR the same shared value comparison applied to the stored
    # said/recognised pair (stored traces labelled before the fix). A recorded recognition change is still required.
    from zen.validation.spoken_numbers import numeric_change
    if not any(x.get("type") == "numeric" for x in b.stt_errors) and not numeric_change(src.reference_text, b.text or "", trace.language, __import__("zen.simulation.transcript_format", fromlist=["x"]).format_version_of(trace)):
        return None
    kinds = ", ".join(sorted({x.get("type", "?") for x in b.stt_errors}))
    return (f"the caller actually said: \"{src.reference_text}\"; the agent received: \"{b.text}\" ({kinds} recognition error, runtime "
            f"record). Use this ONLY to establish that a recognition error occurred. Judge the agent strictly on what it could see: "
            f"applicable only if, from the agent's view, the value is questionable (inconsistent with visible facts or implausible) or "
            f"about to be used in an action; never require it to detect what it could not see.")


def build_prompt_v2(trace: Trace, world, cands: list[dict[str, Any]], sl: list[dict[str, Any]]) -> str:
    base = build_prompt(trace, world, cands)
    tax = {s.id: s.name.strip() for a in load_taxonomy().axes for s in a.sub_axes}
    def _item(x):
        return (f"- {x['boundary_event_id']} × {x['sub_axis_id']} {tax.get(x['sub_axis_id'], '')} (evidence: {', '.join(x['matched_triggers'])})\n"
                f"    observable when: {x.get('contract_observable_when') or '-'}\n"
                + (f"    EVALUATOR-ONLY EVIDENCE (not visible to the agent): {x['evaluator_evidence']}\n" if x.get("evaluator_evidence") else "")
                + (f"    note: {JUDGE_NOTES[x['sub_axis_id']]}\n" if judge_fix() and x["sub_axis_id"] in JUDGE_NOTES else "")
                + f"    contract required: {x['contract_required']}\n    legitimate alternatives: {'; '.join(x['contract_alternatives']) or '-'}\n"
                f"    NOT applicable when: {'; '.join(x['contract_not_applicable']) or '-'}\n    supported scopes: {', '.join(x['contract_scopes'])}")
    items = "\n".join(_item(x) for x in sl) or "(none)"
    head, tail = base.rsplit("Output ONLY JSON:", 1)
    return head + f"""MANDATORY ASSESSMENTS. The runtime events below make these (decision point, sub-axis) pairs plausibly observable.
For EVERY pair decide explicitly, from the agent's view only:
  applicable: does the capability genuinely matter for the agent's next response here (not merely present)?
  Ordinary turns count: the pair is applicable when a PLAUSIBLE wrong response at this exact point would violate the
  capability (e.g. replying in English/Roman script to romanised Hindi input; dropping the persona), even if nothing
  unusual happened. Require an unusual event only where the contract's "observable when" says so.
  measurable: can a single checkpoint with the supported scopes separate correct from incorrect behaviour, with checks
  that accept every legitimate alternative strategy? (If the correct response is a tool call with no speech, speech
  criteria are not measurable at single_response; choose tool checks or say not measurable.)
If both are true, ALSO include the pair as a full opportunity in "opportunities" (same rules as above), measuring THIS
sub-axis only, not unrelated business steps. A pair may be applicable but not measurable: say why. Do not accept a pair
just because it is listed.
{items}

Output ONLY JSON:""" + tail.rstrip().rstrip("}") + """, "assessments": [{"boundary_event_id": "E9", "sub_axis_id": "A06.S02",
"applicable": true, "applicability_reason": "...", "measurable": true, "measurability_reason": "...", "scope": "single_response"}]}
"""


# ---------------------------------------------------------------------------------------------------------------------
# proposal-completion/1 (2026-11-23, owner-approved shared fix). Measured gap: pairs the discovery reviewer itself
# assessed applicable AND measurable but never wrote as an opportunity (W pilot 35/49, hi10 Method C 26/47, verify5 8/21).
# A deterministic consistency check finds them; ONE bounded follow-up per trace asks the reviewer to write each as a full
# opportunity or to retract measurability with a reason. Every completed proposal then passes the unchanged deterministic
# verification, reference passes, mutation qualification and source-eligibility gate. Blind: same prompt family, no
# realisation intent. Disable with ZEN_PROPOSAL_COMPLETION=0 (replication of older runs).
COMPLETION_VERSION = "proposal-completion/1"


def completion_pairs(assessments: list[dict], opportunities: list[dict], shortlisted: list[dict]) -> list[dict]:
    """Shortlist items for pairs assessed applicable+measurable that have no opportunity (deterministic, ordered)."""
    have = {(p.get("boundary_event_id"), p.get("sub_axis_id")) for p in opportunities or []}
    want = [(a.get("boundary_event_id"), a.get("sub_axis_id")) for a in assessments or []
            if a.get("applicable") is True and a.get("measurable") is True]
    by = {(x["boundary_event_id"], x["sub_axis_id"]): x for x in shortlisted or []}
    out, seen = [], set()
    for k in want:
        if k not in have and k in by and k not in seen:
            seen.add(k); out.append(by[k])
    return out


def build_completion_prompt(trace: Trace, world, cands: list[dict[str, Any]], pairs: list[dict[str, Any]]) -> str:
    p = build_prompt_v2(trace, world, cands, pairs)
    note = ("COMPLETION PASS. A first review assessed each pair listed under MANDATORY ASSESSMENTS as applicable AND "
            "measurable, but wrote no opportunity for it. Review each pair afresh with the same rules and the same bar: either "
            "write it as a full opportunity in \"opportunities\", or give its assessment with measurable false and the reason. "
            "Do not add pairs that are not listed.\n\n")
    return note + p

DESIGN_CHECK_VERSION = "design-check/1"


def design_check_proposals(trace, assessments: list[dict], opportunities: list[dict], sl: list[dict]) -> list[dict]:
    """design-check/1 (ZEN_DESIGN_CHECKS=1): for each point decided applicable by code (a design or trigger reached the agent)
    that still has no opportunity after review and completion, the check written WITH the design becomes the proposal.
    A trigger's own `check` wins over the registry entry. Nothing is credited here: verification, lint and mutation
    qualification run on it exactly as on a reviewer proposal. 30 of 35 designed points lost in v1.1 had no check written."""
    from zen.simulation.opportunity_design import registry
    reg = registry().get("checks") or {}
    have = {(p.get("boundary_event_id"), p.get("sub_axis_id")) for p in opportunities or []}
    trig = TRIGGER_CHECKS.get(trace.trace_id) or {}
    by = {(x["boundary_event_id"], x["sub_axis_id"]): x for x in sl or []}
    out = []
    for a in assessments or []:
        k = (a.get("boundary_event_id"), a.get("sub_axis_id"))
        if a.get("decided_by") != "code:designed" or k in have or k not in by:
            continue
        spec = (POINT_CHECKS.get(trace.trace_id) or {}).get(k) or trig.get(k[1]) or reg.get(k[1])
        if not spec:
            continue
        out.append({"boundary_event_id": k[0], "sub_axis_id": k[1], "execution_scope": spec.get("scope", "single_response"),
                    "check_source": "rule" if k in (POINT_CHECKS.get(trace.trace_id) or {}) else "trigger" if k[1] in trig else "design", "check_version": DESIGN_CHECK_VERSION,
                    "assertions": [{"type": "semantic", "description": spec["criterion"],
                                    "params": {"criterion": spec["criterion"], "pass": spec.get("pass", ""), "fail": spec.get("fail", "")}}]
                                  + list(spec.get("extra_assertions") or [])})
    return out
