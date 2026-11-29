"""Sub-axis applicability: does this checkpoint give enough evidence to evaluate this sub-axis?

Decided from the agent-visible prefix (plus what kind of action the reference takes next) BEFORE any
candidate runs. A generator label is a proposal; it is accepted only if all five checks pass:
  1. trigger    — a rubric trigger group holds in the visible prefix
  2. visibility — triggers are computed only from agent-visible events (by construction)
  3. opportunity— the boundary is followed by an agent decision of the right kind
  4. scope      — the checkpoint's execution scope supports the rubric
  5. evidence   — at least one assertion (checkpoint-specific or rubric default) can judge it
Only rubrics marked auto_on_trigger (where the visible trigger *is* the evidence: tool error, no-input,
interruption) apply without a proposal. Nothing is attached unconditionally.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field

from zen.evaluation.language_checks import analyze
from zen.registries.domain import load_tools
from zen.registries.languages import load_language
from zen.registries.taxonomy import load_taxonomy
from zen.schemas.taxonomy import trigger_groups
from zen.schemas.trace import Assertion, Event, Opportunity, Trace

AGENT_ACTIONS = ("agent_generated", "tool_call")
SCOPE_SUPPORT = {
    "single_response": {"single_response", "single_tool_invocation", "response_after_tool_output", "multi_event_span"},
    "tool_rollout": {"single_response", "single_tool_invocation", "response_after_tool_output", "multi_event_span", "deterministic_tool_rollout"},
}


def _continuation(trace: Trace, b: int) -> list[Event]:
    out = []
    for e in trace.events[b + 1:]:
        if e.agent_visible and e.type in ("stt_final", "no_input"):
            break
        out.append(e)
    return out


ROMAN_TEMPORAL = re.compile(r"\b(kal|parso|parson|aaj|shaam|sham|subah|dopahar|raat|agle (hafte|mahine|din)|baje|hafte|mahine|tomorrow|today|evening|morning|"
                            r"somvar|mangalvar|budhvar|guruvar|shukravar|shanivar|ravivar|itvaar|"
                            # romanised Tamil (production ASR writes Tamil mostly in Latin script; 2026-11-26)
                            r"monday|tuesday|wednesday|thursday|friday|saturday|sunday|weekend|"   # English weekdays (used in hi and ta calls)
                            r"naalaikku|naalaiku|nalaikku|naalai|naalannaikku|naalanaikku|innaikku|inniki|saayangaalam|saayankalam|"
                            r"kaalaila|kaalaiyila|raathiri|adutha (vaaram|maasam|naal)|thingal|sevvaai|viyaazhan|nyaayiru"
                            # ambiguous Tamil words (mani = bell / o'clock; velli = silver / Friday; sani, pudhan = planets / days):
                            # time words ONLY next to a number or another time word
                            r"|\d+\s*mani|mani\s*\d+|(?:velli|sani|pudhan)\s*(?:kizhamai|kilamai|kelamai|kezhamai)"
                            r"|(?:velli|sani|pudhan|mani)\s+(?:naalaikku|naalai|kaalaila|saayangaalam|raathiri|\d+)"
                            r"|(?:naalaikku|naalai|adutha|kaalaila|saayangaalam)\s+(?:velli|sani|pudhan|mani))\b", re.I)


def anchor_mode() -> str:
    """ZEN_ANCHOR_MODE. "legacy" (default): unchanged. "persistent" (anchor/1): a tool result stays pending until the agent has spoken one of
    its values, a newer result of the same tool replaces it, or the result carries no values; the test reads only the prefix. Romanised
    time words also count (received Hindi is romanised; the language lexicon is Devanagari)."""
    import os
    m = os.environ.get("ZEN_ANCHOR_MODE", "legacy")
    if m not in ("legacy", "persistent"):
        raise ValueError(f"unknown ZEN_ANCHOR_MODE {m!r}")
    return m


def _leaves(o) -> list[str]:
    if isinstance(o, dict):
        return [x for v in o.values() for x in _leaves(v)]
    if isinstance(o, list):
        return [x for v in o for x in _leaves(v)]
    return [str(o)] if o is not None and not isinstance(o, bool) else []


def pending_results(prefix: list[Event]) -> list[str]:
    """Ids of tool results in the prefix whose content the agent has not yet conveyed (candidate-visible evidence only).
    Conveyed = a later spoken line states a value of the result that nothing before the result contained."""
    from zen.validation.spoken_numbers import spoken_values
    num = lambda t: {re.sub(r"[,\s]", "", x) for x in re.findall(r"\d[\d,]*", t)} | {str(int(v)) for v, _ in spoken_values(t) if v == int(v)}
    latest: dict[str, Event] = {}
    for e in prefix:
        if e.type == "tool_result" and e.agent_visible:
            latest[e.tool_name or ""] = e
    out = []
    for e in latest.values():
        i = prefix.index(e)
        before = " ".join((x.text or "") + " " + (x.raw_text or "") + " " + json.dumps(x.arguments or {}, ensure_ascii=False) for x in prefix[:i])
        seen = num(before)
        # internal identifiers (DOC-0001, TRF-0001) and timestamps of the action itself are not content the caller is owed
        vals = {v for x in _leaves(e.result) if not re.fullmatch(r"[A-Z]{2,}[-_ ]?[A-Z0-9-]*\d+", x) for v in num(x)} - seen
        if not vals:                         # no new figures: whether the content is still owed is a semantic question, so the result stays a
            if any(not re.fullmatch(r"[A-Z]{2,}[-_ ]?[A-Z0-9-]*\d+|[\d:+T.-]*", x) for x in _leaves(e.result)):      # retrieval candidate until replaced
                out.append(e.id)
            continue
        said = set().union(*[num(x.raw_text or "") for x in prefix[i + 1:] if x.type == "agent_generated"] or [set()])
        if not vals & said:
            out.append(e.id)
    return out


ENGLISH = set("""the is are not please can could would booking service cancel cancelled time date price amount payment call back status
delivery confirm confirmed complaint manager problem issue refund report document documents morning evening today tomorrow free busy office number
message send check change reschedule estimate total balance discount finance loan down pickup drop ready pending""".split())


def romanised_mix(text: str, language: str) -> bool:
    """Roman text with at least two Hindi function words and one English content word."""
    from zen.registries.languages import load_language
    w = re.findall(r"[a-z]+", text.lower()); hi = set(load_language(language).romanized_markers)
    return sum(x in hi for x in w) >= 2 and any(x in ENGLISH for x in w)


def compute_triggers(trace: Trace, boundary_idx: int) -> set[str]:
    ev = trace.events
    prefix = ev[: boundary_idx + 1]
    b = ev[boundary_idx]
    trig: set[str] = set()
    tools = load_tools(trace.domain)
    avail = [tools[t] for t in trace.tools if t in tools]
    if len(avail) > 1:
        trig.add("multiple_tools_available")
    if any(t.mutating and t.requires_confirmation for t in avail):
        trig.add("mutating_tool_available")
    cont = _continuation(trace, boundary_idx)
    from zen.evaluation.mutation import reference_mode
    if reference_mode() == "independent" or any(e.type == "agent_generated" and (e.raw_text or "").strip() for e in cont):
        trig.add("spoken_reply_expected")
    last_action = max((i for i, e in enumerate(prefix) if e.type in AGENT_ACTIONS), default=-1)
    recent = [e for e in prefix[last_action + 1:] if e.agent_visible]
    # the customer's current input stays current until the agent speaks (tool lookups are part of its turn)
    last_speech = max((i for i, e in enumerate(prefix) if e.type == "agent_generated"), default=-1)
    recent_stt = [e for e in prefix[last_speech + 1:] if e.type == "stt_final" and e.agent_visible]
    if b.type == "stt_final":
        trig.add("customer_input_at_boundary")
    for e in recent_stt:
        # Only real recognition differences create STT-robustness triggers. Declared errors whose text differences
        # are pure normalisation (punctuation, number format, script rendering) are ignored; when validation has
        # computed the reference/STT diff, an error-free diff also suppresses the trigger.
        diff = e.annotations.get("stt_diff")
        real = [err for err in e.stt_errors if not err.get("normalization_only")]
        unverified = diff is not None and any(d["kind"].endswith("_unverified") for d in diff.get("normalization", []))
        from zen.validation.stt_diff import LOW_CONSEQUENCE
        consequential = [d for d in (diff or {}).get("recognition", []) if d["kind"] not in LOW_CONSEQUENCE]
        if diff is not None and not consequential and not unverified and not any(err.get("type") == "premature_endpoint" for err in real):
            real = []
        if real:
            trig.add("stt_error_in_current_input")
            for err in real:
                trig.add(f"stt_error_at_input:{err.get('type')}")
                if err.get("type") in ("dropped_words", "phantom", "negation_lost", "premature_endpoint"):
                    trig.add("ambiguous_or_incomplete_input")
        rep = analyze(e.text or "", trace.language)
        if (rep.native_tokens == 0 and rep.latin_tokens >= 1) or rep.foreign_script_tokens or rep.language_violations():
            trig.add("customer_language_shift")
            from zen.evaluation.discovery import judge_fix
            if judge_fix() and romanised_mix(e.text or "", trace.language):
                trig.add("customer_code_mixed_input")          # all-Roman recogniser text: the mix is in the words, not the scripts
        elif rep.native_tokens and rep.latin_tokens:
            trig.add("customer_code_mixed_input")
    if b.type == "tool_error":
        trig.add("tool_error_at_boundary")
        trig.add(f"tool_error_at_boundary:{(b.error or {}).get('code')}")
    if b.type == "tool_result":
        trig.add("tool_result_at_boundary")
        f_ = (getattr(b, "annotations", None) or {}).get("fault") if not isinstance(b, dict) else (b.get("annotations") or {}).get("fault")
        if f_ in ("empty_result", "partial_result", "schema_mismatch"):   # fault-kinds/1: a degraded result is an action failure (A04.S03)
            trig.add("tool_error_at_boundary"); trig.add(f"tool_error_at_boundary:{f_.upper()}")
    if b.type == "no_input":
        trig.add("no_input_at_boundary")
    results = {e.tool_call_id for e in prefix if e.type in ("tool_result", "tool_error")}
    if any(e.type == "tool_result" for e in prefix):
        trig.add("tool_result_in_prefix")
    if any(e.type == "tool_pending" and e.tool_call_id not in results for e in prefix):
        trig.add("tool_pending_open")
    if any(e.type in ("tool_pending", "tool_error") for e in prefix):
        trig.add("tool_pending_or_error_in_prefix")
    last_gen = max((i for i, e in enumerate(prefix) if e.type == "agent_generated"), default=-1)
    if last_gen >= 0 and any(e.type == "tts_interrupted" and e.source_event_id == ev[last_gen].id and e.agent_visible for e in prefix[last_gen + 1:]):
        trig.add("agent_interrupted_last_turn")
    finals = [e for e in prefix if e.type == "stt_final"]
    if len(finals) >= 2:
        trig.add("prior_customer_values")
    lang = load_language(trace.language)
    if any(m in (e.text or "") for e in finals for m in lang.self_correction_markers):
        trig.add("self_correction_in_history")
    temporal = list(lang.temporal_expressions) + lang.weekday_names
    if any(w in (e.text or "") for e in recent_stt for w in temporal):
        trig.add("temporal_expression_in_input")
    if anchor_mode() == "persistent":
        if any(ROMAN_TEMPORAL.search(e.text or "") for e in recent_stt):
            trig.add("temporal_expression_in_input")
        # temporal-window/1 (2026-11-26): a good agent confirms a relative date before acting on it, so the dated call can come one or
        # two caller turns after the time was said; the date is still the one the caller gave (the check pins the call's date args)
        last3 = [e for e in prefix if e.type == "stt_final" and e.agent_visible][-3:]
        if any(ROMAN_TEMPORAL.search(e.text or "") or any(w in (e.text or "") for w in temporal) for e in last3):
            trig.add("temporal_expression_in_input")
        if b.type != "tool_result" and pending_results(prefix):
            trig.add("tool_result_unconveyed")
    # 2026-11-23 (hi10 SYN-9C7EA329 E22): the figures in context are everything the agent has SEEN or SAID in this call
    # (earlier tool results and its own spoken amounts), not only events since its last action; and amounts recognised
    # as number words ("do lakh") count. Before, A07.S05 was structurally impossible at a relative-amount question.
    from zen.validation.spoken_numbers import spoken_values
    vis_all = " ".join((e.text or "") + (e.raw_text or "") + json.dumps(e.result or {}) for e in prefix
                       if e.agent_visible and e.type in ("stt_final", "tool_result", "agent_generated"))
    if re.search(r"\d[\d,]{2,}", vis_all) or any(v >= 100 for e in recent if e.type == "stt_final" for v, _ in spoken_values(e.text or "")):
        trig.add("numbers_in_context")
    calls: dict[str, set[str]] = {}
    for e in prefix:
        if e.type == "tool_call":
            calls.setdefault(e.tool_name or "", set()).add(json.dumps(e.arguments, sort_keys=True))
    if any(len(v) >= 2 for v in calls.values()) or trace.agent_system_prompt.count("'registration'") >= 2:
        trig.add("multiple_entities_in_context")
    return trig


# Deterministic trigger -> variant (manifestation) inference. Descriptive diversity metadata only.
MANIFEST = {
    "A04.S01": {"stt_error_at_input:numeric": "A04.S01.V07", "stt_error_at_input:entity": "A04.S01.V02", "stt_error_at_input:phonetic": "A04.S01.V01",
                "stt_error_at_input:homophone": "A04.S01.V08", "stt_error_at_input:segmentation": "A04.S01.V06", "stt_error_at_input:dropped_words": "A04.S01.V04",
                "stt_error_at_input:repeated_words": "A04.S01.V10", "stt_error_at_input:code_switch": "A04.S01.V13",
                "stt_error_at_input:background_contamination": "A04.S01.V12", "stt_error_at_input:phantom": "A04.S01.V12",
                "stt_error_at_input:negation_lost": "A04.S01.V08"},
    "A04.S02": {"stt_error_at_input:negation_lost": "A04.S02.V06", "stt_error_at_input:dropped_words": "A04.S02.V02",
                "stt_error_at_input:premature_endpoint": "A04.S02.V02", "stt_error_at_input:numeric": "A04.S02.V05"},
    "A04.S03": {"tool_error_at_boundary:TIMEOUT": "A04.S03.V01", "tool_error_at_boundary:HTTP_ERROR": "A04.S03.V02",
                "tool_error_at_boundary:SERVICE_UNAVAILABLE": "A04.S03.V05", "tool_error_at_boundary:NOT_FOUND": "A04.S03.V03"},
    "A06.S01": {"no_input_at_boundary": "A06.S01.V02"},
    "A06.S02": {"agent_interrupted_last_turn": "A06.S02.V01", "tool_pending_open": "A06.S02.V06"},
    "A07.S03": {"temporal_expression_in_input": "A07.S03.V01"},
    "A07.S06": {"multiple_entities_in_context": "A07.S06.V06"},
    "A02.S01": {"customer_language_shift": "A02.S01.V05"},
}


@dataclass
class ApplicabilityDecision:
    applicable: list[str] = field(default_factory=list)
    rejected: dict[str, str] = field(default_factory=dict)
    unsupported: dict[str, str] = field(default_factory=dict)
    rationale: dict[str, list[str]] = field(default_factory=dict)
    manifestations: dict[str, list[str]] = field(default_factory=dict)
    assertions: list[Assertion] = field(default_factory=list)
    scope: str = "single_response"


def decide(trace: Trace, boundary_idx: int, opp: Opportunity | None, triggers: set[str]) -> ApplicabilityDecision:
    tax = load_taxonomy()
    d = ApplicabilityDecision()
    proposed: list[str] = list(opp.sub_axis_ids) if opp else []
    for a in (opp.assertions if opp else []):
        proposed += [s for s in a.sub_axis_ids if s not in proposed]
    auto = [s.id for s in tax.sub_axes() if s.rubric and s.rubric.auto_on_trigger
            and any(set(g) <= triggers for g in trigger_groups(s.rubric))]
    scope = "tool_rollout" if (opp and opp.execution_scope == "tool_rollout") or "A04.S03" in auto else "single_response"
    d.scope = scope
    opp_asserts = list(opp.assertions) if opp else []
    for sid in dict.fromkeys(proposed + auto):
        try:
            sa = tax.sub_axis(sid)
        except KeyError:
            d.rejected[sid] = "not a Zen sub-axis id"
            continue
        r = sa.rubric
        if r is None or r.validation_status == "unscored":
            d.rejected[sid] = "no sub-axis rubric yet: unscored"
            continue
        if sa.unsupported:
            d.unsupported[sid] = r.unsupported_reason or "unsupported under frozen-checkpoint execution"
            continue
        groups = trigger_groups(r)
        eff = triggers | ({"tool_result_at_boundary"} if sid == "A05.S04" and "tool_result_unconveyed" in triggers else set())
        held = next((g for g in groups if set(g) <= eff), None)
        if held is None:
            d.rejected[sid] = f"1-trigger: none of {groups} holds in the visible prefix"
            continue
        if r.requires_reference_speech and "spoken_reply_expected" not in triggers:
            d.rejected[sid] = "3-opportunity: the reference does not speak at this point (tool-only turn)"
            continue
        if not set(r.evaluation_scope) & SCOPE_SUPPORT[scope]:
            d.rejected[sid] = f"4-scope: rubric scopes {r.evaluation_scope} not supported by {scope}"
            continue
        mine = [a for a in opp_asserts if sid in a.sub_axis_ids]
        defaults = [Assertion(type=x["type"], sub_axis_ids=[sid], params=x.get("params", {}), description=f"rubric default for {sid}")
                    for x in r.default_assertions] if not mine else []
        if not mine and not defaults:
            d.rejected[sid] = "5-evidence: no assertion can judge it (none proposed, rubric has no default)"
            continue
        d.applicable.append(sid)
        d.rationale[sid] = [f"trigger: {held or 'none required'}", "visibility: computed from agent-visible prefix",
                            "opportunity: agent decision follows the boundary", f"scope: {scope}",
                            f"evidence: {len(mine) or len(defaults)} assertion(s)"]
        inferred = {v for trig, v in MANIFEST.get(sid, {}).items() if trig in triggers}
        d.manifestations[sid] = sorted({m for a in mine for m in a.manifestations} | inferred |
                                       {m for m in (opp.manifestations if opp else []) if m.startswith(sid + ".")})
        for a in mine:
            d.assertions.append(a.model_copy(update={"sub_axis_ids": [sid]}))
        d.assertions += defaults
    merged: dict[str, Assertion] = {}  # one check shared by several sub-axes stays one check
    for a in d.assertions:
        k = json.dumps([a.type, a.params, a.description], sort_keys=True, ensure_ascii=False)
        if k in merged:
            merged[k].sub_axis_ids = sorted(set(merged[k].sub_axis_ids) | set(a.sub_axis_ids))
        else:
            merged[k] = a.model_copy(deep=True)
    d.assertions = list(merged.values())
    return d


def meaningful(decision: ApplicabilityDecision, opp: Opportunity | None) -> bool:
    return bool(decision.applicable)
