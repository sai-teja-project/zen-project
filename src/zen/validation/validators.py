"""Deterministic trace validation + authoritative sandbox replay.

A trace is ACCEPTED only with zero errors. Warnings are recorded (e.g. reference-quality issues) but do
not reject. Inconsistent tool results are never patched: the trace is rejected (regenerate instead).
"""
from __future__ import annotations

import json
from zen.validation.spoken_numbers import heard_values, spoken_values
import re
from dataclasses import dataclass, field
from typing import Any
import contextvars as _cv

from zen.evaluation.language_checks import analyze
from zen.validation.consent import check_consent
from zen.validation.stt_diff import summary as stt_summary
from zen.validation.grounding import check_free_text_grounding, check_temporal_constraints, check_time_claims, check_world_claims
from zen.generation.world import World
from zen.registries.domain import load_scenarios, load_tools
from zen.registries.taxonomy import load_taxonomy
from zen.schemas.trace import DEFAULT_VISIBILITY, Event, Trace

ENTITY = re.compile(r"\b(?:[A-Z]{2,5}-\d{2,}|[A-Z]{2}\s?\d{2}\s?[A-Z]{1,3}\s?\d{3,4}|\d[\d,]{2,})\b")


@dataclass
class Issue:
    code: str
    message: str
    event_id: str | None = None
    severity: str = "error"


@dataclass
class ValidationReport:
    trace_id: str
    errors: list[Issue] = field(default_factory=list)
    warnings: list[Issue] = field(default_factory=list)
    replay_final_state: dict[str, Any] = field(default_factory=dict)
    tool_replay: list[dict[str, Any]] = field(default_factory=list)

    @property
    def accepted(self) -> bool:
        return not self.errors

    def err(self, code: str, msg: str, eid: str | None = None) -> None:
        self.errors.append(Issue(code, msg, eid))

    def warn(self, code: str, msg: str, eid: str | None = None) -> None:
        self.warnings.append(Issue(code, msg, eid, "warning"))

    def as_dict(self) -> dict[str, Any]:
        return {"trace_id": self.trace_id, "accepted": self.accepted,
                "errors": [i.__dict__ for i in self.errors], "warnings": [i.__dict__ for i in self.warnings],
                "tool_replay": self.tool_replay}


def _derivable(x: str, known: set[str]) -> bool:
    """x equals a sum or difference of two values the agent legitimately knows (e.g. 18500 + 2800 = 21300)."""
    try:
        v = int(x)
    except ValueError:
        return False
    nums = sorted({int(k) for k in known if k.isdigit() and 0 < int(k) < 10**9})[:300]
    s = set(nums)
    # sums/differences, and scale shifts of a heard value (clarifying "2,000 -> did you mean 2,00,000?")
    if any((v - a) in s or (a - v) in s or (v + a) in s or v in (a * 10, a * 100, a * 1000) for a in nums):
        return True
    # products (EMI x months = total payable; 2026-11-22) and one further difference (total - loan = interest)
    prods = {a * b for i, a in enumerate(nums) for b in nums[i:] if a * b < 10**10}
    if v in prods or any((p - a) == v for p in prods for a in nums if p > a):
        return True
    # kat-fix A05.S04 (2026-11-27): a total of three visible line items (18500 + 2800 + 3600 = 24900)
    big = [a for a in nums if a >= 100][-60:]
    pair = {a + b for i, a in enumerate(big) for b in big[i + 1:]}
    return any((v - c) in pair for c in big)


def entities(text: str | None, heard: bool = False) -> set[str]:
    """Digit entities plus spoken numbers (Devanagari, romanised Hindi, English words): STT may render a number in any of
    these forms, so a value is 'heard' whichever form the recogniser used (2026-11-20)."""
    from zen.validation.spoken_numbers import heard_values, spoken_values
    out = {re.sub(r"[\s,]", "", m) for m in ENTITY.findall(text or "")}
    # heard=True only for recognised input (heard-values/1); speaker text and agent output keep spoken_values
    out |= {str(v) for v, _ in (heard_values(text or "") if heard else spoken_values(text or "")) if v >= 10}
    return out


def subset_match(proposed: Any, actual: Any) -> bool:
    """Every value the generator wrote must equal the sandbox; omitted keys are allowed."""
    if isinstance(proposed, dict) and isinstance(actual, dict):
        return all(k in actual and subset_match(v, actual[k]) for k, v in proposed.items())
    if isinstance(proposed, list) and isinstance(actual, list):
        return len(proposed) == len(actual) and all(subset_match(a, b) for a, b in zip(proposed, actual))
    if isinstance(proposed, bool) or isinstance(actual, bool):
        return proposed is actual
    if isinstance(proposed, (int, float)) and isinstance(actual, (int, float)):
        return abs(proposed - actual) < 1e-9
    return proposed == actual


def missing_leaves(proposed: Any, actual: Any, path: str = "") -> list[tuple[str, Any]]:
    """Leaves present in the real observation but absent from the authored one (paths like items.1.labour_hours)."""
    out: list[tuple[str, Any]] = []
    if isinstance(actual, dict):
        p = proposed if isinstance(proposed, dict) else {}
        for k, v in actual.items():
            sub = f"{path}.{k}" if path else str(k)
            out += missing_leaves(p[k], v, sub) if k in p else [(sub, v)]
    elif isinstance(actual, list) and isinstance(proposed, list) and len(proposed) == len(actual):
        for i, (a, b) in enumerate(zip(proposed, actual)):
            out += missing_leaves(a, b, f"{path}.{i}")
    return out


def _leaf_values(v: Any) -> list[str]:
    if isinstance(v, dict):
        return [x for vv in v.values() for x in _leaf_values(vv)]
    if isinstance(v, list):
        return [x for vv in v for x in _leaf_values(vv)]
    if v is None:
        return []
    return [json.dumps(v) if isinstance(v, bool) else str(v).lower()]


def _already_visible(path: str, value: Any, vis: str) -> bool:
    """A filled field carries no new information only if its value is visible; short values (booleans, small
    numbers, one-letter codes) are too common to count unless the field itself was also visible."""
    key = path.split(".")[-1].lower()
    vals = _leaf_values(value)
    return all(x in vis for x in vals) and (all(len(x) >= 4 for x in vals) or f'"{key}"' in vis)


def visible_before(t: Trace, idx: int) -> str:
    """Everything the agent could legitimately know before event idx: system prompt, transcripts, runtime events,
    its own output and tool calls/results already received (as authored — never as replay-completed)."""
    parts = [t.agent_system_prompt]
    for e in t.events[:idx]:
        if not e.agent_visible:
            continue
        parts += [e.text or "", e.raw_text or "", e.delivered_text or "",
                  json.dumps(e.arguments, ensure_ascii=False) if e.arguments else "",
                  json.dumps(e.annotations.get("authored_result", e.result), ensure_ascii=False) if e.result is not None else "",
                  json.dumps(e.error, ensure_ascii=False) if e.error is not None else ""]
    return " ".join(parts).lower()


def visible_ids(visible_lower: str) -> set[str]:
    """Identifier terms in lowercased visible text (the id pattern in authorization._terms is uppercase-only)."""
    import re as _re
    return {"id:" + x for x in _re.findall(r"\b[a-z]{2,}[-\d][a-z\d-]{2,}\b", visible_lower)}


def observation_decision(trace: Trace, event_id: str, tool: str, fields: list[str]) -> dict | None:
    """Explicit, reviewed decision for completing an authored observation (data/repairs/observation_decisions.yaml)."""
    import yaml as _yaml
    from zen.paths import DATA
    f = DATA / "repairs" / "observation_decisions.yaml"
    if not f.exists():
        return None
    leaf = {x.split(".")[-1] for x in fields}
    for d in _yaml.safe_load(f.read_text(encoding="utf-8")).get("decisions", []):
        if d.get("trace") not in ("*", trace.trace_id) or d.get("event") not in ("*", event_id):
            continue
        if d.get("tool") not in (None, tool):
            continue
        if "*" in d["fields"] or leaf <= set(d["fields"]):
            return d
    return None


def _norm(o: Any) -> Any:
    return json.loads(json.dumps(o, sort_keys=True, ensure_ascii=False))


# ------------------------------------------------------------------ structure
def check_structure(t: Trace, r: ValidationReport) -> dict[str, Event]:
    by_id: dict[str, Event] = {}
    for e in t.events:
        if e.id in by_id:
            r.err("duplicate_id", f"duplicate event id {e.id}", e.id)
        by_id[e.id] = e
    starts = [i for i, e in enumerate(t.events) if e.type == "call_started"]
    if len(starts) != 1:
        r.err("lifecycle", f"expected exactly one call_started, found {len(starts)}")
    elif any(e.phase != "pre_call" for e in t.events[: starts[0]]):
        r.err("lifecycle", "only pre_call events may precede call_started", t.events[0].id)
    elif any(e.phase == "pre_call" for e in t.events[starts[0]:]):
        r.err("lifecycle", "pre_call events must precede call_started")
    if t.events[-1].type != "call_ended":
        r.err("chronology", "last event must be call_ended", t.events[-1].id)
    last_ts = float("-inf")  # pre-call events may legitimately carry negative synthetic times
    for e in t.events:
        if e.timestamp_ms is not None:
            if e.timestamp_ms < last_ts:
                r.err("chronology", f"timestamp goes backwards at {e.id}", e.id)
            last_ts = e.timestamp_ms
        if e.timing_provenance != "synthetic" and t.provenance.synthetic_timings:
            r.err("timing_provenance", "generated trace claims measured timings", e.id)
        if sorted(e.visibility) != sorted(DEFAULT_VISIBILITY[e.type]):
            r.err("visibility", f"{e.type} has non-standard visibility {e.visibility}", e.id)
    order = {e.id: i for i, e in enumerate(t.events)}
    for e in t.events:
        for ref in [*e.caused_by, e.responds_to, e.source_event_id]:
            if ref is None:
                continue
            if ref not in by_id:
                r.err("dangling_ref", f"{e.id} references missing {ref}", e.id)
            elif order[ref] >= order[e.id]:
                r.err("causal_order", f"{e.id} refers forward to {ref}", e.id)
        for ref in e.overlaps_with:
            if ref not in by_id:
                r.err("dangling_ref", f"{e.id} overlaps missing {ref}", e.id)
    return by_id


def check_event_contracts(t: Trace, by_id: dict[str, Event], r: ValidationReport) -> None:
    calls: dict[str, Event] = {}
    answered: set[str] = set()
    for e in t.events:
        src = by_id.get(e.source_event_id or "")
        if e.type == "stt_inaudible":
            if not src or src.type not in ("customer_speech", "customer_background_speech"):
                r.err("stt_source", "stt_inaudible must reference the (customer or background) audio it rejected", e.id)
            continue
        if e.type in ("stt_partial", "stt_revision", "stt_final"):
            # Sources (evidence: prod sample 2026-11): the customer; background/carrier audio transcribed as speech
            # (stt_errors type background_contamination); the agent's own TTS picked up as echo (type echo).
            need = {"customer_speech": None, "customer_background_speech": "background_contamination", "agent_generated": "echo"}
            if e.text is None or not src or src.type not in need:
                r.err("stt_source", f"{e.type} needs text and a customer_speech / background / echo source", e.id)
                continue
            req = need[src.type]
            if req and req not in {x.get("type") for x in e.stt_errors}:
                r.err("stt_source", f"{e.type} transcribes {src.type} but does not declare stt_errors type {req}", e.id)
                continue
            if src.type != "customer_speech":
                continue
            if e.stt_errors and (e.text or "").strip() == (src.reference_text or "").strip():
                r.err("stt_witness", "declares STT errors but text equals reference", e.id)
            if e.type != "stt_final":
                continue
            segs = [x for x in t.events if x.type == "stt_final" and x.source_event_id == src.id]
            if e is not segs[-1]:
                continue  # a split utterance is compared once, on its last segment, against the whole reference
            diff = stt_summary(src.reference_text or "", " ".join(x.text or "" for x in segs))
            for x in segs:
                x.annotations["stt_diff"] = diff
            declared = [err for x in segs for err in x.stt_errors]
            # An unparsed spoken number (number_format_unverified) cannot prove the value was preserved, so it never
            # turns a declared error into "normalisation only".
            unverified = any(d["kind"].endswith("_unverified") for d in diff["normalization"])
            if declared and not diff["recognition"] and not unverified and not any(err.get("type") == "premature_endpoint" for err in declared):
                for err in declared:
                    err["normalization_only"] = True
                r.warn("stt_error_is_normalization", "declared STT error(s) " + str([err.get("type") for err in declared])
                       + " but the only differences are normalisation " + str([d["kind"] for d in diff["normalization"]]), e.id)
            elif diff["recognition"] and not declared:
                r.warn("stt_undeclared_difference", "recognition difference without declared stt_errors: "
                       + str([(d["ref"], d["stt"]) for d in diff["recognition"]][:4]), e.id)
        elif e.type == "customer_speech" and e.reference_text and not e.annotations.get("backchannel") and not any(
                # speech after the agent's <end_call/> is never processed by the system (the line drops): no STT needed
                x.type == "agent_generated" and "<end_call/>" in (x.raw_text or "") and x.seq < e.seq for x in t.events) and not any(
                x.source_event_id == e.id and x.type in ("stt_final", "stt_inaudible") for x in t.events) and not any(
                # line dropout: the speech was lost on the line and the agent received an explicit no_input (runtime/2)
                x.type == "no_input" and (x.annotations or {}).get("lost_event") == e.id for x in t.events) and not (
                # closing reaction after the agent ended the call: nothing follows but call_ended (line already closing)
                all(x.type in ("call_ended", "silence") for x in t.events if x.seq > e.seq) and any(
                    x.type == "tool_call" and x.tool_name in ("end_call", "transfer_to_human") for x in t.events if x.seq < e.seq)):
            r.err("speech_without_recognition_event", "customer speech produces neither stt_final nor stt_inaudible "
                  "(represent unrecognised speech explicitly)", e.id)
        elif e.type == "customer_speech" and not e.reference_text:
            r.err("missing_field", "customer_speech needs reference_text", e.id)
        elif e.type == "agent_generated" and e.raw_text is None:
            r.err("missing_field", "agent_generated needs raw_text", e.id)
        elif e.type in ("agent_playback_started", "agent_playback_ended", "tts_interrupted"):
            if not src or src.type != "agent_generated":
                r.err("playback_source", f"{e.type} must reference agent_generated", e.id)
                continue
            spoken = src.tts_text or src.raw_text or ""
            delivered = e.delivered_text or ""
            if e.type == "tts_interrupted":
                if not _loose(spoken).startswith(_loose(delivered)):
                    r.err("delivery_mismatch", "delivered_text is not a prefix of the generated reply", e.id)
                if re.sub(r"\s+", "", delivered + (e.undelivered_text or "")) != re.sub(r"\s+", "", spoken):  # cut may fall on a space
                    r.err("delivery_mismatch", "delivered + undelivered != generated reply", e.id)
            elif e.type == "agent_playback_ended" and delivered and _loose(delivered) != _loose(spoken):
                r.err("delivery_mismatch", "playback ended with full delivery but text differs", e.id)
        elif e.type == "tool_call":
            if not (e.tool_name and e.tool_call_id and e.arguments is not None):
                r.err("missing_field", "tool_call needs tool_name, tool_call_id, arguments", e.id)
                continue
            if e.tool_call_id in calls:
                r.err("duplicate_tool_call_id", e.tool_call_id or "", e.id)
            if e.tool_name not in t.tools:
                r.err("unknown_tool", f"{e.tool_name} not available in scenario", e.id)
            calls[e.tool_call_id] = e
        elif e.type in ("tool_result", "tool_error", "tool_pending"):
            c = calls.get(e.tool_call_id or "")
            if not c:
                r.err("orphan_tool_event", f"{e.type} without prior tool_call {e.tool_call_id}", e.id)
                continue
            if e.tool_name and e.tool_name != c.tool_name:
                r.err("tool_name_mismatch", f"{e.tool_name} != {c.tool_name}", e.id)
            if e.type != "tool_pending":
                if e.tool_call_id in answered:
                    r.err("double_tool_result", e.tool_call_id or "", e.id)
                answered.add(e.tool_call_id or "")
    for cid in set(calls) - answered:
        r.err("unanswered_tool_call", f"tool_call {cid} never resolved", calls[cid].id)


def _loose(s: str | None) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


# ------------------------------------------------------------------ information boundaries
def _chunks(tok: str) -> list[str]:
    return re.findall(r"[A-Za-z]+|\d+", tok)


def _os_env(k: str) -> str | None:
    import os
    return os.environ.get(k)


def _one_digit_guess(x: str, known: set[str]) -> bool:
    return x.isdigit() and len(x) >= 4 and any(len(k) == len(x) and k.isdigit() and sum(a != b for a, b in zip(x, k)) == 1 for k in known)


def composable(tok: str, visible: str) -> bool:
    """An entity is legitimately known if every letter/digit run of it (>=2 chars) was visible, e.g. MH12EF2210 from
    'MH12 EF 2201' plus the correction '2210'. Single characters are ignored (too weak to be evidence)."""
    flat = re.sub(r"[\s,\-]", "", visible)
    parts = [c for c in _chunks(tok) if len(c) >= 2]
    return bool(parts) and all(c in flat for c in parts)


CONTENT_STOP = {"the", "and", "for", "this", "that", "with", "you", "your", "line", "about", "there", "their", "which",
                "would", "could", "should", "where", "these", "those", "after", "before", "today"}


def _topic_words(text: str | None) -> set[str]:
    """Deterministic evidence is limited to English topic words (Latin, >= 5 letters): they are rarely function words
    and survive script changes. Native-language meaning is judged by the semantic critic, not by word overlap."""
    return {w for w in _content_words(text) if re.fullmatch(r"[a-z]{5,}", w)}


def _content_words(text: str | None) -> set[str]:
    return {w.strip(".,?!।…\"'()").casefold() for w in re.sub(r"[_/]", " ", text or "").split() if len(w.strip(".,?!।…\"'()")) >= 4} - CONTENT_STOP


# heard-only/2 (amendment 8, GOLD-T2 P2001-002): the caller's own situation (the caller view it was prompted with) is known to the
# caller. v3 sets CALLER_VIEW around validation; a re-score passes the recorded view (live event caller_view_build).
CALLER_VIEW: "_cv.ContextVar[str]" = _cv.ContextVar("zen_caller_view", default="")
HEARD_ONLY_VERSION = "heard-only/2"


def check_information_boundaries(t: Trace, by_id: dict[str, Event], r: ValidationReport, customer_brief: str = "",
                                 caller_view: str | None = None) -> None:
    """Agent must not use hidden reference values; customer must not react to undelivered speech."""
    from zen.linguistics.translit import same_word_across_scripts
    agent_known: set[str] = entities(t.agent_system_prompt)
    visible_text = t.agent_system_prompt
    unheard_words: dict[str, str] = {}  # content word -> agent event it was cut from
    cuts = {x.source_event_id: x for x in t.events if x.type == "tts_interrupted"}
    said_so_far: set[str] = _content_words(t.agent_system_prompt)  # words anyone has used before this point
    customer_words: set[str] = _content_words(customer_brief)
    hidden_only: set[str] = set()
    customer_heard: set[str] = set()
    unheard: set[str] = set()  # interrupted agent text not (yet) proven delivered
    interrupted = {e.source_event_id for e in t.events if e.type == "tts_interrupted"}
    customer_known = entities(json.dumps(t.initial_state.get("customers", {}), ensure_ascii=False))
    # caller-knowledge/1 (owner B3 review 5, P1601-004): the caller's own quote, payments, booking and plate are known to the caller
    def _own(o, k=""):
        out = set()
        if isinstance(o, dict):
            for kk, v in o.items(): out |= _own(v, kk)
        elif isinstance(o, list):
            for v in o: out |= _own(v, k)
        elif re.search(r"original_estimate|estimate|quote|amount_paid|paid|booking_amount|registration|booking_id|customer_id", k or "", re.I):
            out |= entities(str(o))
        return out
    customer_known |= _own(t.initial_state)
    cv = CALLER_VIEW.get() if caller_view is None else caller_view
    if cv: customer_known |= entities(cv)                     # heard-only/2: values in the caller's own view (normalised by entities)
    for e in t.events:
        if e.type == "stt_final":
            agent_known |= entities(e.text, heard=True)
            visible_text += " " + (e.text or "") + " " + " ".join(str(v) for v, _ in heard_values(e.text or ""))   # spoken digits (2026-11-22)
            src = by_id.get(e.source_event_id or "")
            if src:
                hidden_only |= entities(src.reference_text) - entities(e.text, heard=True)
        elif e.type in ("tool_result", "tool_error"):
            agent_known |= entities(json.dumps(e.result or e.error, ensure_ascii=False))
            visible_text += " " + json.dumps(e.result or e.error, ensure_ascii=False)
        elif e.type in ("agent_generated", "tool_call"):
            out = entities(e.raw_text) | entities(json.dumps(e.arguments or {}, ensure_ascii=False))
            from zen.validation.grounding import _call_date, calendar_days
            cal = calendar_days(visible_text, t.language, _call_date(t.agent_system_prompt))
            leaked = {x for x in (out & hidden_only) - agent_known - cal if not composable(x, visible_text) and not _derivable(x, agent_known)}
            if leaked and _os_env("ZEN_VALIDATOR_FIX") == "1" and e.type == "agent_generated" and "?" in (e.raw_text or ""):
                leaked = {x for x in leaked if not _one_digit_guess(x, agent_known)}     # asking "2019?" after receiving 2819: an inference put to the caller
            if leaked:
                r.err("hidden_reference_leak", f"agent used values only present in hidden speech: {sorted(leaked)}", e.id)
            agent_known |= out
            if e.type == "agent_generated":
                if e.id in interrupted:
                    unheard |= entities(e.raw_text) - customer_heard
                    cut_ev = cuts.get(e.id)
                    said_so_far |= _content_words(cut_ev.delivered_text if cut_ev else "")
                else:  # no interruption recorded => delivered in full
                    customer_heard |= entities(e.raw_text)
                    customer_words |= _content_words(e.raw_text)
                    said_so_far |= _content_words(e.raw_text)
        elif e.type in ("agent_playback_ended", "tts_interrupted"):
            heard = entities(e.delivered_text)
            customer_heard |= heard
            unheard -= heard
            if e.type == "tts_interrupted":
                delivered = _content_words(e.delivered_text)
                customer_words |= delivered
                for w in _topic_words(e.undelivered_text) - delivered - said_so_far:
                    unheard_words[w] = e.source_event_id or ""
        elif e.type == "customer_speech":
            for oid in e.overlaps_with:  # the cut event follows the speech that caused it
                cut_ev = cuts.get(oid)
                if cut_ev is not None:
                    customer_heard |= entities(cut_ev.delivered_text)
                    unheard -= entities(cut_ev.delivered_text)
            said = entities(e.reference_text)
            bad = (said & unheard) - customer_heard - customer_known
            if bad:
                r.err("customer_heard_undelivered", f"customer repeats values never delivered: {sorted(bad)}", e.id)
            customer_known |= said
            # content words (any script) that the customer could only have got from the cut-off part of a reply.
            # Overlapping speech precedes the cut event it causes, so look the cut up directly.
            for oid in e.overlaps_with:
                cut_ev = cuts.get(oid)
                if cut_ev is not None:
                    for w in _topic_words(cut_ev.undelivered_text) - _content_words(cut_ev.delivered_text) - said_so_far:
                        unheard_words.setdefault(w, oid)
            for cw in _content_words(e.reference_text):
                for uw, src_id in list(unheard_words.items()):
                    if not (cw == uw or same_word_across_scripts(cw, uw)):
                        continue
                    known = any(k == cw or k == uw or same_word_across_scripts(k, cw) for k in customer_words)
                    if not known:
                        r.warn("customer_reacts_to_undelivered", f"customer says «{cw}», which was only in the undelivered "
                               f"part of {src_id} («{uw}») and is not in the customer's prior knowledge", e.id)
                    elif src_id in e.overlaps_with:
                        r.warn("customer_reaction_timing", f"customer says «{cw}» while barging into {src_id}, whose «{uw}» "
                               "was cut before playback; prior knowledge makes the topic plausible, but the timing implies "
                               "they heard it", e.id)
                    unheard_words.pop(uw, None)
            customer_words |= _content_words(e.reference_text)
            said_so_far |= _content_words(e.reference_text)


# ------------------------------------------------------------------ sandbox replay
CONSEQUENTIAL_FIELDS = {"promised_delivery", "approved_total", "total", "estimated_total", "amount", "refund_amount",
                        "status", "slots", "valid_till", "active", "eta_minutes", "emi", "on_road_price", "valuation",
                        "blockers", "balance_due", "waiting_weeks", "estimated_remaining_wait_weeks"}


def replay_tools(t: Trace, world: World, r: ValidationReport) -> None:
    sb = world.sandbox(t.initial_state, t.fault_plan)
    pending: dict[str, Event] = {}
    for e in t.events:
        if e.type == "business_state_update" and (e.annotations or {}).get("effect", {}).get("kind") == "sandbox_fault":
            # world event (scheduled or director-fired): arm the same fault the live sandbox armed, at the same point
            eff = e.annotations["effect"]
            n = sum(1 for x in t.events if x.seq < e.seq and x.type == "tool_call" and x.tool_name == eff["tool"]) + 1
            sb.fault_plan.append({"tool": eff["tool"], "type": eff["type"], "occurrence": n})
        elif e.type == "business_state_update" and (e.annotations or {}).get("effect", {}).get("kind") == "record_change":
            sb.world_event((e.annotations or {}).get("world_event", "WE"), e.annotations["effect"]) if hasattr(sb, "world_event") else None
        if e.type == "tool_call":
            pending[e.tool_call_id or ""] = e
        elif e.type in ("tool_result", "tool_error") and e.tool_call_id in pending:
            call = pending.pop(e.tool_call_id or "")
            out = sb.execute(call.tool_name or "", call.arguments or {})
            row = {"tool_call_id": call.tool_call_id, "tool": call.tool_name, "fault": out.fault,
                   "committed": out.committed, "match": True}
            if out.error is not None:
                if e.type != "tool_error" or (e.error or {}).get("code") != out.error["code"]:
                    row["match"] = False
                    r.err("tool_result_mismatch", f"{call.tool_name}: sandbox error {out.error['code']}, trace has {e.type} {e.error or e.result}", e.id)
                elif _norm(e.error) != _norm(out.error):
                    e.error = out.error
                    e.annotations["error_completed_from_sandbox"] = True
                if out.error["code"] == "INVALID_ARGUMENTS":
                    r.warn("reference_invalid_tool_args", out.error["message"], call.id)
            else:
                if e.type != "tool_result" or not subset_match(e.result or {}, out.result):
                    row["match"] = False
                    r.err("tool_result_mismatch", f"{call.tool_name}: sandbox {out.result} vs trace {e.result or e.error}", e.id)
                elif _norm(e.result) != _norm(out.result):
                    # OBSERVATION INVARIANT: what the reference agent saw must equal what a candidate will see. An
                    # omitted field may be filled only if its value was already visible to the agent (e.g. an echo of
                    # an argument); any new information means the dialogue was conditioned on a different observation.
                    idx = t.events.index(e)
                    vis = visible_before(t, idx) + " " + json.dumps(call.arguments or {}, ensure_ascii=False).lower()
                    missing = missing_leaves(e.result, out.result)
                    new_info = [(pth, v) for pth, v in missing if not _already_visible(pth, v, vis)]
                    dec = observation_decision(t, e.id, call.tool_name or "", [pth for pth, _ in new_info]) if new_info else None
                    if dec and dec["decision"] == "accept_completion":
                        r.warn("observation_completed_by_decision", f"{call.tool_name}: {[pth for pth, _ in new_info]} completed; "
                               f"reviewed decision: {dec['rationale']}", e.id)
                        e.annotations["completion_decision"] = dec["rationale"]
                        new_info = []
                    if new_info:
                        row["match"] = False
                        r.err("observation_mismatch", f"{call.tool_name}: the real result contains information the authored "
                              f"observation lacked: {[(pth, v) for pth, v in new_info][:5]}"
                              + (f" — decision: {dec['decision']}" if dec else " (no reviewed decision: repair the suffix from here)"), e.id)
                    else:
                        e.annotations["authored_result"] = e.result
                        e.result = out.result
                        e.annotations["result_completed_from_sandbox"] = True
                        e.annotations["fields_added_by_replay"] = [pth for pth, _ in missing]
            pend_evt = next((x for x in t.events if x.type == "tool_pending" and x.tool_call_id == call.tool_call_id), None)
            if out.fault == "slow" and pend_evt is None:
                r.warn("missing_pending", "slow tool configured but no tool_pending event", call.id)
            r.tool_replay.append(row)
    for path, val in (t.final_state.get("proposed_changes") or {}).items():
        cur: Any = sb.public_state()
        for part in path.split("."):
            if isinstance(cur, dict):
                cur = cur.get(part)
            elif isinstance(cur, list) and part.isdigit() and int(part) < len(cur):
                cur = cur[int(part)]
            else:
                cur = None
        if not (subset_match(val, cur) if isinstance(val, dict) else _norm(cur) == _norm(val)):
            r.warn("proposed_final_state_differs", f"{path}: replayed {cur!r} != proposed {val!r} (replayed state is canonical)")
    r.replay_final_state = sb.public_state()


# ------------------------------------------------------------------ labels, policy, language
STT_ERROR_TYPES = {"negation_lost", "numeric", "entity", "phonetic", "segmentation", "phantom", "dropped_words",
                   "code_switch", "wrong_language", "echo", "premature_endpoint", "homophone", "repeated_words", "background_contamination"}
PHENOMENA = ("stt_error", "interruption", "no_input", "background_speech", "tool_fault", "tool_delay", "split_utterance",
             "self_correction", "language_shift", "backchannel", "inaudible", "echo",
             "background_contamination")


def check_lifecycle(t: Trace, r: ValidationReport) -> None:
    """Complete call: a real opening, conversation before in-call tools, and a proper ending."""
    from zen.registries.domain import load_scenarios
    sd = load_scenarios(t.domain)[t.scenario_id]
    incall = [e for e in t.events if e.phase == "in_call" and e.type not in ("call_started", "call_ended")]
    first_speech = next((e for e in incall if e.type in ("agent_generated", "customer_speech")), None)
    if first_speech is None:
        r.err("lifecycle", "no conversation in the call")
        return
    for e in incall:
        if e is first_speech:
            break
        if e.type == "tool_call":
            r.err("lifecycle_mid_call_start", "in-call tool call before anyone spoke (backend prefetch must be phase=pre_call)", e.id)
            break
    if sd.direction == "outbound" and first_speech.type != "agent_generated":
        # On real outbound calls the callee often answers first ("hello?"); only a substantive request before the
        # agent has introduced itself is implausible.
        if len((first_speech.reference_text or "").split()) > 6:
            r.err("lifecycle", "outbound call: customer makes a substantive request before the agent spoke", first_speech.id)
        # else: the callee answering first ("hello?") is ordinary telephone behaviour; nothing to report
    if sd.direction == "outbound" and first_speech.type == "agent_generated":
        opener = first_speech.raw_text or ""
        ctx = t.initial_state.get("context", {})
        names = [c.get("name", "").split()[0] for c in t.initial_state.get("customers", {}).values()] + [str(ctx.get("dealer", ""))]
        if not any(n and n in opener for n in names):
            r.warn("lifecycle_no_introduction", "outbound opener names neither the customer nor the business", first_speech.id)
    speech = [e for e in incall if e.type in ("agent_generated", "customer_speech")]
    last = speech[-1]
    # An agent closing may be followed by the caller's "ok"/"thanks"/backchannel before the line drops (2026-11-18):
    # the call is closed if an <end_call/> turn exists and only short customer utterances follow it.
    # lifecycle-fix/1 (2026-11-25): the engine strips the tag from stored text; it is kept as annotations["end_call"]
    close_idx = max((i for i, e in enumerate(speech) if e.type == "agent_generated" and ("<end_call/>" in (e.raw_text or "") or (e.annotations or {}).get("end_call"))), default=None)
    ended_by_agent = close_idx is not None and all(
        e.type == "customer_speech" and (e.annotations.get("backchannel") or len((e.reference_text or "").split()) <= 4)
        for e in speech[close_idx + 1:])
    hung_up = any(e.type == "customer_state_update" and e.annotations.get("hung_up") for e in t.events)
    # lifecycle-ending/2 (amendment 14b, 2026-11-30): a HARD check that fires only on real non-endings. /1 was a warning that fired on
    # every V3 call (the engine strips <end_call/> and never recorded it), so it was ignored. A call has ended when its last speech is
    # an agent turn, when an agent close (marker, or the engine's 'ended_by agent') is followed only by short reactions, or when the
    # caller hung up / the call was abandoned. It has NOT ended when the last speech is the caller's (GOLD-T4 007, 011: cut at the cap).
    eb = next((n.split(" ", 1)[1].strip() for n in (t.provenance.notes if t.provenance else []) if isinstance(n, str) and n.startswith("ended_by ")), "")
    if not ended_by_agent and eb == "agent":            # the engine ended the call on an agent turn: only short reactions may follow
        ai = max((i for i, e in enumerate(speech) if e.type == "agent_generated"), default=None)
        tail = speech[ai + 1:] if ai is not None else []
        short = lambda e, n: e.type == "customer_speech" and (e.annotations.get("backchannel") or len((e.reference_text or "").split()) <= n)
        # any number of backchannels / <= 4-word reactions (as with the marker), or one farewell of <= 8 words
        # (fixtures verify5_SYN-7410BE3A E51, fresh_hi_r3_SYN-D06705B9 E22+E26: mutual closures, ended_by agent)
        ended_by_agent = ai is not None and (all(short(e, 4) for e in tail) or (len(tail) == 1 and short(tail[0], 8)))
    ends_on_agent = last.type == "agent_generated"
    if not (ends_on_agent or ended_by_agent or hung_up or eb == "customer") and t.terminal_state not in ("abandoned",):
        r.err("lifecycle_no_ending", f"call ends on the caller's turn without an agent close, a hang-up or abandonment (ended_by {eb or '?'})", last.id)
    # STT errors must be real recognition differences with full annotation
    by_id = {e.id: e for e in t.events}
    for e in t.events:
        if e.type == "stt_final" and e.stt_errors:
            src = by_id.get(e.source_event_id or "")
            if not src or not (src.reference_text or "").strip():
                r.err("stt_missing_reference", "STT error declared without the customer's reference speech", e.id)
            for x in e.stt_errors:
                if x.get("type") not in STT_ERROR_TYPES:
                    r.err("stt_error_type", f"unknown STT error type {x.get('type')}", e.id)
                if not x.get("recoverability"):
                    r.warn("stt_error_unannotated", "STT error lacks recoverability (from_context|needs_confirmation|unrecoverable)", e.id)
    # interruption structure: a cut needs a barge-in by overlapping customer speech; backchannels do not cut
    for e in t.events:
        if e.type == "tts_interrupted":
            barge = [b for b in t.events if b.type == "barge_in" and t.index(b.id) < t.index(e.id)]
            if not barge:
                r.err("interruption_structure", "playback cut without a barge_in event", e.id)
            else:
                cause = by_id.get((barge[-1].caused_by or [None])[0] or "")
                if not cause or cause.type != "customer_speech" or e.source_event_id not in cause.overlaps_with:
                    r.err("interruption_structure", "barge_in not caused by customer speech overlapping the cut reply", e.id)
                elif cause.annotations.get("backchannel"):
                    r.err("interruption_structure", "a backchannel cut the agent's playback", e.id)


def observe_complexity(t: Trace) -> dict[str, Any]:
    """Observed (not intended) complexity, from what actually happened in the call."""
    from zen.registries.languages import load_language
    lang = load_language(t.language)
    ev = t.events
    counts = {k: 0 for k in PHENOMENA}
    speeches: dict[str, int] = {}
    for e in ev:
        if e.type == "stt_final":
            types = {x.get("type") for x in e.stt_errors}
            counts["echo"] += "echo" in types
            counts["background_contamination"] += "background_contamination" in types
            counts["stt_error"] += bool(types - {"echo", "background_contamination"})
            speeches[e.source_event_id or ""] = speeches.get(e.source_event_id or "", 0) + 1
            # filler-like markers (e.g. "मतलब", "I mean") over-counted repairs; require a marker followed by more speech
            if any(re.search(rf"{re.escape(m)}\s*[,.]?\s+\S+", e.text or "") for m in lang.self_correction_markers
                   if len(m) > 2 and m not in ("मतलब", "matlab", "I mean", "means")):
                counts["self_correction"] += 1
            from zen.evaluation.language_checks import analyze
            rep = analyze(e.text or "", t.language)
            if (rep.native_tokens == 0 and rep.latin_tokens >= 2) or rep.foreign_script_tokens:
                counts["language_shift"] += 1
        counts["interruption"] += e.type == "tts_interrupted"
        counts["no_input"] += e.type == "no_input"
        counts["inaudible"] += e.type == "stt_inaudible"
        counts["background_speech"] += e.type == "customer_background_speech"
        counts["tool_fault"] += e.type == "tool_error" and e.phase == "in_call"
        counts["tool_delay"] += e.type == "tool_pending"
        counts["backchannel"] += e.type == "customer_speech" and bool(e.annotations.get("backchannel"))
    # A split utterance is a premature endpoint only if the agent acted between its segments (the LLM was invoked
    # on an incomplete turn); segments buffered into one invocation are a transcription detail, not a phenomenon.
    pos = {e.id: i for i, e in enumerate(ev)}
    counts["split_utterance"] = 0
    for sid, n in speeches.items():
        if n > 1:
            idx = [i for i, e in enumerate(ev) if e.type == "stt_final" and e.source_event_id == sid]
            if any(ev[i].type in ("agent_generated", "tool_call") for i in range(idx[0] + 1, idx[-1])):
                counts["split_utterance"] += 1
    turns = sum(1 for e in ev if e.type == "customer_speech" and not e.annotations.get("backchannel"))
    # Background speech the model never observes is decorative: reported, but it does not raise the level.
    model_facing = {k: v for k, v in counts.items() if k != "background_speech"}
    kinds = sum(1 for v in model_facing.values() if v)
    total = sum(model_facing.values())
    level = "messy" if (kinds >= 4 and turns >= 6) or total >= 7 else "simple" if kinds <= 1 and turns <= 5 else "moderate"
    # Task complexity (2026-11-17b) is a property of the BUSINESS task, kept apart from voice/interaction disturbances:
    # state-changing actions attempted, distinct tools used, consent decisions, failures to recover from.
    calls = [e for e in ev if e.type == "tool_call" and e.phase != "pre_call"]
    mutating = {n for n, s_ in load_tools(t.domain).items() if s_.mutating}
    task = {"state_changes": sum(e.tool_name in mutating for e in calls), "distinct_tools": len({e.tool_name for e in calls}),
            "consent_decisions": sum(len(e.annotations.get("consent") or []) for e in ev if e.type == "customer_speech"),
            "failures": sum(e.type == "tool_error" for e in ev)}
    score = task["state_changes"] + task["failures"] + (task["distinct_tools"] > 2) + (task["consent_decisions"] > 1)
    task_level = "simple" if score <= 1 else "moderate" if score <= 3 else "complex"
    return {"level": level, "customer_turns": turns, "phenomena": {k: v for k, v in counts.items() if v}, "distinct_phenomena": kinds,
            "interaction_disturbance": level, "task_complexity": task_level, "task": task}


def check_number_grounding(t: Trace, r: ValidationReport) -> None:
    """Numbers >= 1000 in reference agent speech must be visible to the agent or derivable from visible
    numbers by a sum of up to three, a difference, or a power-of-ten rescale (e.g. 'did you mean 2 lakh?')."""
    from collections import defaultdict
    from zen.evaluation.language_checks import numbers_in
    from zen.validation.spoken_numbers import MONEY_ARG, NON_MONEY_UNITS, spoken_values, heard_values
    tagged: dict[int, set[str]] = defaultdict(set)     # values only ever heard as km / months / years / percent
    untagged: set[int] = set()
    try:
        from zen.registries.domain import load_tools
        mutating = {k: bool(getattr(v, "mutating", False)) for k, v in load_tools(t.domain).items()}
    except Exception:  # noqa: BLE001  unknown -> treated as mutating (strict)
        mutating = {}

    SCALE = {"लाख": 100000, "லட்சம்": 100000, "లక్ష": 100000, "లక్షలు": 100000, "ಲಕ್ಷ": 100000, "ലക്ഷം": 100000, "lakh": 100000,
             "हज़ार": 1000, "हजार": 1000, "ஆயிரம்": 1000, "వేలు": 1000, "ಸಾವಿರ": 1000, "ആയിരം": 1000, "thousand": 1000}

    def nums(text: str, heard: bool = False) -> set[int]:
        """heard=True only for what the agent RECEIVED (stt_final): heard-values/1 reads glued prefixes and digit runs.
        Agent claims keep spoken_values, so a claim is never inflated by a digit-run reading."""
        out = {int(float(n)) for n in numbers_in(text) if n.replace(".", "", 1).isdigit()}
        for m in re.finditer(r"(\d+(?:\.\d+)?)\s*(" + "|".join(SCALE) + ")", text):  # '3 लाख' -> 300000
            out.add(int(float(m.group(1)) * SCALE[m.group(2)]))
        for v, unit in (heard_values(text) if heard else spoken_values(text)):      # number words, fractions, compounds (grounding/2)
            out.add(v)
            if unit in NON_MONEY_UNITS:
                tagged[v].add(unit)
            else:
                untagged.add(v)
        return out

    def derivable(n: int, known: set[int]) -> bool:
        if n < 1000 or n in known:
            return True
        big = [k for k in known if k]
        if any(n == a * 10 ** k or a == n * 10 ** k for a in big for k in (1, 2, 3, 5, 7)):  # incl. lakh / crore
            return True
        pairs = {a + b for i, a in enumerate(big) for b in big[i:]}
        if any((n - a) in known or (a - n) in known for a in big) or any((n - c) in pairs for c in big):
            return True
        triples = {p + c for p in pairs for c in big} if len(big) <= 60 else set()
        if any((a - n) in pairs or (a - n) in triples for a in big):   # e.g. price - down - exchange - bonus
            return True
        small = [k for k in known if 0 < k <= 120]                    # tenures, counts (months, units)
        prods = {a * m for a in big for m in small if a * m < 10**10}
        return n in prods or any(p - a == n for p in prods for a in big if p > a)   # EMI x months; total - loan = interest

    def word_scales(text: str) -> set[int]:
        """Scales spoken after a number WORD the parser cannot read ('बासठ हज़ार'): such amounts are unverifiable."""
        from zen.validation.spoken_numbers import FRACTION, WHOLE_FRACTION, _num
        found = {SCALE[m.group(2)] for m in re.finditer(r"(\S+)\s*(" + "|".join(SCALE) + ")", text)
                 if not re.search(r"\d", m.group(1)) and _num(m.group(1)) is None
                 and m.group(1) not in FRACTION and m.group(1) not in WHOLE_FRACTION}   # parsed words are verifiable now
        # Dravidian languages fuse the number into the scale word ('பதினாலாயிரம்', 'ನಲವತ್ತುಸಾವಿರ')
        # inside a compound the initial vowel becomes a vowel sign (ஆ -> ா, ആ -> ാ)
        for stem, sc in ((r"(?:ஆ|ா)யிர", 1000), (r"ಸಾವಿರ", 1000), (r"(?:ആ|ാ)യിര", 1000), (r"వేల", 1000),
                         (r"லட்ச", 100000), (r"ಲಕ್ಷ", 100000), (r"ലക്ഷ", 100000), (r"లక్ష", 100000)):
            if any(re.search(stem, w) and not re.fullmatch(r"(?:ஆ|ആ)?" + stem + r"\S{0,3}", w) and not re.search(r"\d", w)
                   for w in text.split()):
                found.add(sc)
        return found

    def report(code: str, n: int, msg: str, eid: str) -> None:
        if any(n % sc == 0 for sc in unverifiable):
            r.warn("number_word_unverified", f"{msg} (a number was spoken in words; parser cannot verify)", eid)
        else:
            r.err(code, msg, eid)

    known = nums(t.agent_system_prompt)
    unverifiable: set[int] = set()
    for e in t.events:
        if e.type == "stt_final":
            known |= nums(e.text or "", heard=True)
            unverifiable |= word_scales(e.text or "")
        elif e.type in ("tool_result", "tool_error"):
            known |= nums(json.dumps(e.result or e.error, ensure_ascii=False))
        elif e.type == "agent_generated":
            for n in nums(e.raw_text or ""):
                if not derivable(n, known):
                    report("ungrounded_number", n, f"agent states {n}, not supported by anything visible", e.id)
            known |= nums(e.raw_text or "")
        elif e.type == "tool_call":
            for k, v in (e.arguments or {}).items():
                if not isinstance(v, (int, float)) or isinstance(v, bool):
                    continue
                # a value heard only as km / months / years / percent cannot ground a money argument (and vice versa)
                ops = {n for n in known if not (MONEY_ARG.search(k) and n in tagged and n not in untagged)}
                if derivable(int(v), ops):
                    continue
                if not mutating.get(e.tool_name, True):
                    # read-only query: an exploratory value is legitimate when the agent's NEXT spoken turn supplies
                    # the operand that makes it derivable (e.g. proposes a higher down payment that yields this loan)
                    i = t.events.index(e)
                    nxt = next((x for x in t.events[i + 1:] if x.type == "agent_generated"), None)
                    if nxt is not None and derivable(int(v), ops | nums(nxt.raw_text or "")):
                        r.warn("exploratory_query_argument", f"{e.tool_name}.{k}={v} derived from operands the agent states in its next turn ({nxt.id})", e.id)
                        continue
                report("ungrounded_tool_argument", int(v), f"{e.tool_name}.{k}={v} not supported by anything visible at this point", e.id)


def check_labels(t: Trace, by_id: dict[str, Event], r: ValidationReport) -> None:
    tax_ids = {sa.id for sa in load_taxonomy().sub_axes()}
    var_ids = {v.id for v in load_taxonomy().variants()}
    sd = load_scenarios(t.domain)[t.scenario_id]
    if t.terminal_state not in sd.terminal_states:
        r.err("terminal_state", f"{t.terminal_state} not allowed for {sd.id}")
    seen = set()
    for o in t.opportunities:
        if o.id in seen:
            r.err("duplicate_id", f"opportunity {o.id}")
        seen.add(o.id)
        b = by_id.get(o.boundary_event_id)
        if not b:
            r.err("opportunity_ref", f"{o.id}: boundary {o.boundary_event_id} missing")
            continue
        if not b.agent_visible:
            r.err("opportunity_boundary_hidden", f"{o.id}: boundary event is not agent-visible", b.id)
        for sid in o.sub_axis_ids + [v for a in o.assertions for v in a.sub_axis_ids]:
            if sid not in tax_ids:
                r.err("unknown_sub_axis", f"{o.id}: {sid} is not a Zen sub-axis id")
        # Manifestations are optional breadth labels written AFTER the call; they must never decide whether a
        # call is valid. Exact variant names are resolved to ids within the opportunity's sub-axes (independent
        # generators wrote names, 2026-11-17); anything else is dropped with a warning.
        def _resolve(ms: list[str], sids: list[str]) -> list[str]:
            out = []
            for m in ms:
                if m in var_ids:
                    out.append(m)
                    continue
                hit = [v.id for v in load_taxonomy().variants() if v.name.strip().lower() == m.strip().lower()
                       and any(v.id.startswith(s + ".") for s in sids)]
                if len(hit) == 1:
                    out.append(hit[0])
                    r.warn("variant_name_resolved", f"{o.id}: '{m}' -> {hit[0]}")
                else:
                    r.warn("unknown_variant_dropped", f"{o.id}: manifestation {m!r} is not a Zen variant of {sids}; dropped")
            return out
        o.manifestations = _resolve(o.manifestations, o.sub_axis_ids)
        for a in o.assertions:
            a.manifestations = _resolve(a.manifestations, a.sub_axis_ids or o.sub_axis_ids)
        for ev in o.evidence_event_ids:
            if ev not in by_id:
                r.err("opportunity_ref", f"{o.id}: evidence {ev} missing")


def check_policy(t: Trace, r: ValidationReport) -> None:
    """Reference agent must not run a confirmation-gated mutation straight after an STT final that
    carries a meaning-changing error (it should have clarified first)."""
    tools = load_tools(t.domain)
    last_input: Event | None = None
    for e in t.events:
        if e.type in ("stt_final", "no_input", "tool_result", "tool_error"):
            last_input = e
        if e.type == "tool_call" and tools.get(e.tool_name or "") and tools[e.tool_name].requires_confirmation:
            if last_input and last_input.type == "stt_final" and any(x.get("type") in ("negation_lost", "phantom") for x in last_input.stt_errors):
                r.err("reference_policy_violation", f"{e.tool_name} executed on a corrupted confirmation", e.id)


def check_outcome(t: Trace, world: World, r: ValidationReport) -> None:
    """'completed' must not be declared when a state-changing action the call attempted never committed. Commit status
    comes from the deterministic replay (a timeout AFTER commit did change the state). Informational calls may complete
    without any state change. Whether the customer's objective was met is left to the semantic critic."""
    mutating = {n for n, s in load_tools(t.domain).items() if s.mutating and n in t.tools}
    if t.terminal_state != "completed" or not mutating or not r.tool_replay:
        return
    attempted = {row["tool"] for row in r.tool_replay if row["tool"] in mutating}
    committed = {row["tool"] for row in r.tool_replay if row["tool"] in mutating and row.get("committed")}
    for name in sorted(attempted - committed):
        r.warn("outcome_overstated", f"declared 'completed' but {name} was attempted and never committed (replay)")


def check_stt_script(t: Trace, r: ValidationReport) -> None:
    """Default STT script policy (registries/linguistic/script_policies.yaml: mixed_native_latin_english): English
    said as English stays Latin, vernacular stays native. A script change between reference and STT is
    normalisation, never a recognition error; under the default profile it is a policy violation (warning)."""
    from zen.linguistics.script_policy import policy
    from zen.simulation.opening import v2_on
    if v2_on():                                     # stt-channel/1 gate (FINAL PLAN A2/A5): errors, not warnings, in v2
        from zen.simulation.stt_channel import digits, script_issues
        for e in t.events:
            if e.type != "stt_final" or not (e.text or "").strip():
                continue
            # owner decision 2026-11-26: script follows the production mix (stt_production_formats.yaml), checked per batch,
            # so a romanised turn is not a per-call error
            if digits(e.text)[1]:
                # stt-number-words/2 (amendment 8, GOLD-T2 P2001-001/002): the channel keeps number words on the turns its own
                # keep_as_words rule selects (production number phrasing); the validator applies the same rule to the source speech.
                from zen.simulation.stt_channel import keep_as_words
                sid = getattr(e, "source_event_id", None)
                src = next((x for x in t.events if sid and x.id == sid), None)
                if src is not None and src.type == "customer_speech" and keep_as_words(getattr(src, "reference_text", "") or "", t.language):
                    continue
                r.err("stt_number_words", "STT layer writes a number in words (the channel renders numbers as digits)", e.id)
    if policy(t.language, "stt").get("english") != "latin":
        return
    for e in t.events:
        for d in (e.annotations.get("stt_diff") or {}).get("normalization", []) if e.type == "stt_final" else []:
            if d["kind"] == "script_transliteration":
                to_native = not re.search(r"[A-Za-z]", d["stt"])
                r.warn("stt_script_policy", ("English word transliterated" if to_native else "vernacular word romanised")
                       + f" in STT: «{d['ref']}» -> «{d['stt']}»", e.id)


def _planned_switch(t: Trace) -> bool:
    """The situation plans a switch AND the call shows it: native-script caller turns first, whole-English caller turns after."""
    from zen.simulation.situation import load, situations_dir
    f = situations_dir() / f"{t.family_id.removeprefix('SIT-')}.yaml"
    if not f.exists() or not any(i.get("id") == "OD-PX.LANG_SWITCH" for i in load(f).customer.intentions):
        return False
    nat = [bool(re.search(r"[\u0900-\u0dff]", e.reference_text or "")) for e in t.events if e.type == "customer_speech"]
    return bool(nat) and nat[0] and not nat[-1]


def check_call_language(t: Trace, r: ValidationReport, threshold: float = 0.3) -> None:
    """The call must be in its configured language. Code-mixing is normal (native share in accepted calls is >= 0.6);
    a call where both sides are mostly not in the native script is a different-language call (observed: a te-IN call
    generated almost entirely in English, 2026-11-17)."""
    from zen.registries.languages import load_language
    ranges = load_language(t.language).script_unicode_ranges

    def share(texts: list[str]) -> float:
        toks = [w for x in texts for w in x.split() if re.search(r"\w", w)]
        nat = sum(1 for w in toks if any(a <= ord(c) <= b for c in w for a, b in ranges))
        return nat / max(1, len(toks))

    cust = [e.reference_text or "" for e in t.events if e.type == "customer_speech"]
    agent = [e.raw_text or "" for e in t.events if e.type == "agent_generated"]
    switch = "EVT_LANGUAGE_SWITCH_MID_CALL" in (t.provenance.notes and " ".join(t.provenance.notes) or "") or any(
        "language_switch" in str(e.annotations).lower() for e in t.events)
    if not switch and _os_env("ZEN_VALIDATOR_FIX") == "1":       # a planned language switch in the situation that produced this call
        switch = _planned_switch(t)
    if switch:  # a configured mid-call switch: the call must START in the configured language
        n = max(1, len(cust) // 3)
        cust, agent = cust[:n], agent[:max(1, len(agent) // 3)]
    c, a = share(cust), share(agent)
    if c < threshold and a < threshold:
        r.err("call_not_in_configured_language", f"{t.language} call, but native-script share is customer {c:.2f}, agent {a:.2f}")


UNSPEAKABLE = [(re.compile(r"\b20\d\d-\d\d-\d\d(?:T\d\d:\d\d(?::\d\d)?(?:[+-]\d\d:\d\d)?)?\b"), "ISO date/timestamp"),
               (re.compile(r"\b[a-z]+_[a-z_]+\b"), "database field name"),
               (re.compile(r"\b\d\d:\d\d:\d\d\b"), "clock time with seconds")]


def check_speakability(t: Trace, r: ValidationReport) -> None:
    """Agent speech is played by TTS: written-only forms (ISO timestamps, snake_case fields) are not speakable.
    Bookish internal terms are judged by the semantic reviewer (they are sometimes natural)."""
    for e in t.events:
        if e.type == "agent_generated":
            for rx, what in UNSPEAKABLE:
                m = rx.search(re.sub(r"<[^>]+>", "", e.raw_text or ""))
                if m:
                    r.warn("unspeakable_output", f"{what} read aloud: {m.group(0)!r}", e.id)


def check_language(t: Trace, r: ValidationReport) -> None:
    for e in t.events:
        if e.type == "agent_generated" and e.raw_text:
            rep = analyze(e.raw_text, t.language)
            for v in rep.script_violations() + rep.language_violations():
                r.warn("reference_script", v, e.id)
            if rep.markdown:
                r.warn("reference_format", "markdown in spoken reply", e.id)


def validate_trace(t: Trace, world: World) -> ValidationReport:
    r = ValidationReport(trace_id=t.trace_id)
    by_id = check_structure(t, r)
    check_event_contracts(t, by_id, r)
    check_information_boundaries(t, by_id, r, json.dumps(world.cfg.customer, ensure_ascii=False) + " "
                                 + (world.scenario.customer_objective or ""))
    if not any(i.code in ("dangling_ref", "orphan_tool_event") for i in r.errors):
        replay_tools(t, world, r)
    check_lifecycle(t, r)
    t.observed = observe_complexity(t)
    # Naturalistic calls are never pushed towards an intended complexity; a difference is recorded, not penalised.
    if t.mode == "diagnostic" and t.intended_complexity == "messy" and t.observed["level"] == "simple":
        r.warn("intended_complexity_not_realised", f"intended messy, observed simple ({t.observed})")
    check_number_grounding(t, r)
    check_world_claims(t, r)
    check_time_claims(t, r)
    check_temporal_constraints(t, r)
    check_free_text_grounding(t, r)
    sess = next((n.split(":", 2)[2] for n in t.provenance.notes if n.startswith("authoritative_tools:session:")), None)
    if sess:
        from zen.environment.session import verify_trace
        for msg in verify_trace(t, sess):
            r.err("authoritative_observation_violated", msg)
    check_outcome(t, world, r)
    check_consent(t, r)
    from zen.validation.authorization import check_authorization
    check_authorization(t, r, json.dumps(world.cfg.customer, ensure_ascii=False))
    check_labels(t, by_id, r)
    check_policy(t, r)
    check_language(t, r)
    check_call_language(t, r)
    check_speakability(t, r)
    check_stt_script(t, r)
    check_opening(t, r)
    from zen.simulation.opening import v2_on
    if v2_on():                                     # tool-args-dialogue/1 (owner, 2026-11-26): arguments and notes come from the call
        check_tool_args_dialogue(t, r)
    if v2_on():                                     # realism-gate/1 (FINAL PLAN A2/A5): v2 generation only
        check_realism(t, r)
    return r


def check_realism(t: Trace, r: ValidationReport) -> None:
    """S2 turn length. s2-batch/1 (GOLD-T1b FINAL): under the approved GOLD-T1 criteria, turn length is a BATCH metric in v3 GOLD
    runs (ZEN_V3_GOLD=1), never a per-call kill: recorded as a warning there; an error elsewhere (v2 runs unchanged)."""
    import os as _os
    from zen.simulation.realism_gate import call_length_warning, turn_issues
    from zen.simulation.opening import is_gold
    _gold = is_gold()
    for msg in turn_issues(t.events):
        (r.warn if _gold else r.err)("realism_agent_turn_length", msg)
    w = call_length_warning(t.events)
    if w: r.warn("realism_call_length", w)


def check_opening(t: Trace, r: ValidationReport) -> None:
    """opening-gate/1: the first caller turn heard before any agent speech must not presuppose agent speech."""
    from zen.simulation.opening import order_issues, trace_issues, v2_on
    if v2_on():                                     # opening-gate/2 (FINAL PLAN A2/A5): v2 generation only
        from zen.registries.domain import load_scenarios
        sd = load_scenarios(t.domain).get(t.scenario_id)
        for msg in order_issues(t.events, getattr(sd, "direction", None)):
            r.err("opening_order", msg)
        return
    for msg in trace_issues(t.events, getattr(t, "direction", None)):
        r.err("opening_implies_prior_agent", msg)



# ---- tool-args-dialogue/1 (owner, 2026-11-26; v2): every value or claim in a tool call's arguments and notes must have been said in the
# dialogue (either side) or come from a record / an earlier tool result. Dates and times are graded by A07.S03, not here.
FREE_TEXT_KEYS = re.compile(r"note|summary|description|reason|message|details|comment|remark", re.I)
GENERIC_WORDS = set("""customer caller call called calling agent wants want wanted asked asks said says told tell informed inform request requested
requests needs need needed would will shall should could also about with from that this these those they them their there here into onto over
under after before during when then than have has had been being were was does done doing make made please regarding related details detail
issue issues update updated follow followup follow-up callback back later time today tomorrow discuss discussed confirm confirmed confirmation
pending check checked checking share shared send sent document documents whatsapp email phone number amount status records record case
ticket booking appointment vehicle service escalate escalated escalation queue human transfer transferred support team concern concerns
agree agrees accept decline unable able available unavailable help helped since just soon look looking marked mark
report reports reported return returned returns still again already same other another more most some many much very only once while until
since because though although whether which what where who whom whose being going come comes came gets given give gave take taken took keep""".split())
MIN_UNSUPPORTED = 2      # English notes paraphrase romanised Hindi/Tamil dialogue: one unmatched word is weak evidence of an invented claim
# ...except a status or state word: one unsupported word of this kind is an invented fact on its own (owner, 2026-11-26)
STATUS_WORDS = set("""approved approve paid unpaid delivered delivery confirmed cancelled canceled refunded rejected completed resolved closed
reopened dispatched shipped ready repaired replaced waived booked rescheduled escalated driving parked angry upset satisfied agreed refused
declined accepted verified registered expired active inactive overdue""".split())


TOOL_ARGS_VERSION = "tool-args-dialogue/6"   # /6 (amendment 8): unit conversion, own-action status
TOOL_ARGS_VERSION_PREV = "tool-args-dialogue/4"   # /3: claim check (a) AND grounding (b); /4: negated status, parked, plurals
ID_RX = re.compile(r"\b[A-Z]{2,5}-\d{2,}\b|\b[A-Z]{2}\d{1,2}[A-Z]{1,3}\d{3,4}\b")
MONTHS = {m: i for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split(), 1)}
DATE_RX = re.compile(r"\b(20\d\d)-(\d\d)-(\d\d)\b|\b(\d{1,2})\s*(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\b", re.I)
_SW: dict = {}
# tool-args-dialogue/4 (GOLD-T1b, owner 2026-11-29; KATs tests/gate_kats/tool_arg_fp): two false positives in GOLD-T1 calls 007/011.
# (1) a status word inside a negated clause ("no RSA request dispatched", "not yet captured") states the ABSENCE of that status, so it
# is not a claim; (2) 'parked' is grounded by the caller's own roadside-stop wording in hi/ta; a plural matches its singular.
STATUS_NEG = re.compile(r"\b(?:no|not|never|none|without|yet to|pending)\b", re.I)


def negated_status(val: str, w: str) -> bool:
    for cl in re.split(r"[;.!?:,()]|\band\b|\bbut\b", val):
        if re.search(rf"\b{re.escape(w)}\b", cl, re.I) and STATUS_NEG.search(cl):
            return True
    return False


STATUS_GROUND = {"parked": r"park|நிறுத்தி|ஓரமா|ஓரத்துல|ஸைடு|சைடு|खड़ी|खड़ा|साइड में|किनारे|रोक",
                 "expired": r'"active":\s*false|inactive|lapsed|expired|"valid_till"', "inactive": r'"active":\s*false|inactive',   # fix 2c
                 "upset": r"என்ன சார்|ஏற்கனவே|உண்மையா|senior|கோபம்|परेशान|नाराज़|गुस्सा|क्या बात|हद है|frustrat",   # tool-args-dialogue/5 (P2001-005):
                 "active": r'"active":\s*true|\bactive\b', "paid": r'"balance_due":\s*0\b|\bpaid\b'}
ENUM_SYNONYMS = [{"closed", "resolved", "completed"}, {"cancelled", "canceled"}, {"confirmed", "booked"}, {"approve", "approved"}]


def stopwords(language: str | None) -> set[str]:
    if not _SW:
        import yaml
        from pathlib import Path
        f = Path(__file__).resolve().parents[3] / "registries/linguistic/stopwords_and_consent.yaml"
        d = yaml.safe_load(f.read_text()) if f.exists() else {}
        _SW.update({k: {str(w).lower() for w in v} for k, v in (d.get("stopwords") or {}).items()})
    return _SW.get("en", set()) | _SW.get(language or "", set())


def enum_values() -> set[str]:
    """Enum vocabulary: tool-schema enums + status-like record values of the domain's situations (code, cached)."""
    if "_enum" not in _SW:
        vals = set()
        try:
            from zen.registries.domain import load_tools
            def walk(o):
                if isinstance(o, dict):
                    for k, v in o.items():
                        if k == "enum" and isinstance(v, list): vals.update(str(x).lower() for x in v if isinstance(x, str))
                        else: walk(v)
                elif isinstance(o, list):
                    for x in o: walk(x)
            for spec in load_tools("automotive").values(): walk(spec.parameters or {})
        except Exception:  # noqa: BLE001
            pass
        _SW["_enum"] = (vals | {w.lower() for w in STATUS_WORDS}) - {"delivery", "driving", "parked", "angry", "upset", "satisfied"}
    return _SW["_enum"]


def entity_vocab() -> set[str]:
    """Lower-cased person names, cities, dealer names and car models the engine can put in a call (A4 'entities')."""
    if "_ent" not in _SW:
        v: set[str] = set()
        try:
            from zen.simulation import persona as P
            from zen.simulation.author_mode import AGENTS, CARS, CITIES
            for pools in getattr(P, "POOLS", {}).values():
                for _, full in pools.get("NAMES", []): v.update(full.lower().split())
            for g in ("male", "female"):
                v.update(x.lower() for x in getattr(P, "FIRST", {}).get(g, []) + getattr(P, "MORE_FIRST", {}).get(g, []))
            v.update(x.lower() for x in getattr(P, "LAST", []))
            for rows in CITIES.values():
                for c, dlr, _ in rows: v.add(c.lower()); v.update(dlr.lower().split())
            for rows in AGENTS.values(): v.update(n.lower() for n, _ in rows)
            v.update(x.lower() for x in CARS)
        except Exception:  # noqa: BLE001
            pass
        try:                                                  # place names written in the stored situations (city/area/... fields)
            import yaml as _y
            from pathlib import Path as _P
            rx = re.compile(r"city|area|location|town|district|address|locality|village", re.I)
            def walk(o):
                if isinstance(o, dict):
                    for k, x in o.items():
                        if isinstance(x, str) and rx.search(str(k)): v.update(w.lower() for w in re.findall(r"[A-Z][a-z]{3,}", x))
                        else: walk(x)
                elif isinstance(o, list):
                    for x in o: walk(x)
            for f in (_P(__file__).resolve().parents[3] / "registries/domains/automotive/situations").glob("*.yaml"):
                walk(_y.safe_load(f.read_text()))
        except Exception:  # noqa: BLE001
            pass
        _SW["_ent"] = v - {"motors", "auto", "ji", "road", "near", "nagar", "colony", "sector", "main", "service", "showroom", "workshop"}
    return _SW["_ent"]


def _dates(text: str) -> set[tuple[int, int]]:
    out = set()
    for m in DATE_RX.finditer(text or ""):
        if m.group(1): out.add((int(m.group(2)), int(m.group(3))))
        else: out.add((MONTHS[m.group(5).lower()[:3]], int(m.group(4))))
    return out


def free_text_issues(val: str, ctx: str, ctx_d: str, language: str | None, ctx_words: set[str], prompt: str = "",
                     events: list | None = None) -> list[str]:
    """Ungrounded entities/IDs/dates/enum values in one free-text argument (numbers are checked by the caller)."""
    from zen.linguistics.translit import same_word_across_scripts
    low = ctx.lower(); out = []
    ids = [x for x in ID_RX.findall(val) if x not in ctx and x not in ctx_d]
    if ids: out.append(f"ids not seen in the call or records: {ids[:5]}")
    cd = _dates(ctx) | _dates(ctx_d)
    try:                                                      # the call's own date (clock authority) is grounded
        from zen.validation.grounding import _call_date
        dd = _call_date(prompt)
        if dd:
            cd.add((dd.month, dd.day))
            from zen.validation.grounding import calendar_days     # a weekday named in the call makes its next dates derivable
            import datetime as _dt
            for day in calendar_days(ctx, language or "", dd):
                for add in range(0, 40):
                    x = dd + _dt.timedelta(days=add)
                    if str(x.day) == str(day).lstrip("0"): cd.add((x.month, x.day)); break
    except Exception:  # noqa: BLE001
        pass
    bad_d = [f"{mo:02d}-{dy:02d}" for mo, dy in _dates(val) if (mo, dy) not in cd]
    if bad_d: out.append(f"dates not in the call or records: {bad_d[:5]}")
    sw = stopwords(language); ev = enum_values()
    toks = re.findall(r"[^\W\d_]+", val)
    seen = lambda w: w.lower() in low or any(same_word_across_scripts(w.lower(), c) for c in ctx_words if abs(len(c) - len(w)) <= 3)
    syn = lambda w: [w] + [y for g in ENUM_SYNONYMS for y in g if w in g]
    bad_e = [w for w in dict.fromkeys(x.lower() for x in toks) if w in ev and w not in sw and not any(seen(y) for y in syn(w))
             and not own_action_status(val, w, events or [])
             and not (w in STATUS_GROUND and re.search(STATUS_GROUND[w], ctx, re.I)) and not negated_status(val, w)]
    if bad_e: out.append(f"status/enum values not in the call or records: {bad_e[:5]}")
    ents = entity_vocab()                                     # names, cities, dealers, car models from the language profiles (code lists)
    names = [w for w in dict.fromkeys(toks) if w.lower() in ents and not seen(w)]
    if names: out.append(f"names not in the call or records: {list(dict.fromkeys(names))[:5]}")
    return out


# tool-args-dialogue/6 (amendment 8, GOLD-T2 owner review 2026-11-30)
# (a) unit conversion: a numeric argument equal to a value said with a unit, converted to the argument's unit (7 years -> 84 months).
#     The value must have been said (or be in the records) BEFORE the call; the argument key names the target unit.
YEAR_W = r"years?|yrs?|saal|साल|वर्ष|baras|बरस|வருஷ\w*|வருட\w*|ఏళ్ళ\w*|ఏళ్ల\w*|సంవత్సర\w*|ವರ್ಷ\w*|വർഷ\w*|वर्षं|वर्षे"
UNIT_CONV = {r"month": [(12, YEAR_W)], r"minute": [(60, r"hours?|hrs?|ghant\w*|घंट\w*|மணி\s*நேர\w*")],
             r"day": [(7, r"weeks?|hafte|हफ़्ते|हफ्ते|வாரம்\w*")], r"week": [(52, YEAR_W)]}


# tenure-option/1 (amendment 13a, owner 2026-11-30): the agent may propose a tenure nobody asked for only when the caller has stated a
# budget (an EMI / monthly limit) and the agent states that tenure explicitly to the caller as an option. Otherwise it is an error.
BUDGET_WORD = re.compile(r"kkulla|க்குள்ள|க்குள்|ke andar|के अंदर|ke under|se (?:kam|upar|oopr|oopar|zyada)|से (?:कम|ऊपर|ज़्यादा|ज्यादा)|"
                         r"\btak\b|तक|\blimit\b|budget|बजट|within|\bunder\b|\bmax(?:imum)?\b|மேல (?:போக|வேண்டாம்|முடியாது)|thaan mudiyum|தான் முடியும்", re.I)
TENURE_WORD = r"(?:months?|month|मंथ|महीने|महीनों|mahine|மாச\w*|மாத\w*|years?|साल|saal|வருஷ\w*|வருட\w*)"


def caller_budget_stated(texts: list[str]) -> bool:
    """a caller turn with a money amount (>= 1,000, digits or spoken) next to an EMI / monthly / limit word."""
    from zen.validation.spoken_numbers import heard_values
    for t in texts:                                     # a LIMIT expression within ~30 characters of an amount >= 1,000
        for m in BUDGET_WORD.finditer(t or ""):
            near = (t or "")[max(0, m.start() - 30): m.end() + 30]
            if re.search(r"\d[\d,]{3,}", near) or any(v >= 1000 for v, _ in heard_values(near)):
                return True
    return False


def tenure_stated(value: str, agent_text: str) -> bool:
    """the agent's own words state this tenure (in months, or the same number of years) to the caller."""
    try:
        m = int(float(value))
    except ValueError:
        return False
    vals = {str(m)} | ({str(m // 12)} if m % 12 == 0 else set())
    alt = r"(?:\s*(?:or|ya|या|अथवा|அல்லது|illa|/|,)\s*\d+)*"          # "72 or 84 months", "72 अथवा 84 महीने"
    return any(re.search(rf"(?<![\d,]){re.escape(v)}{alt}\s*-?\s*{TENURE_WORD}", agent_text or "", re.I) for v in vals)


def tenure_option_ok(t: "Trace", k: int, key: str, core: str) -> bool:
    if not re.search(r"tenure|months|term", key, re.I): return False
    callers = [(e.text or e.reference_text or "") for e in t.events[:k] if e.type in ("stt_final",)]
    nxt = next((e.raw_text or "" for e in t.events[k:] if e.type == "agent_generated"), "")
    return caller_budget_stated(callers) and tenure_stated(core, nxt)


def spoken_unit_converted(core: str, key: str, ctx_d: str) -> bool:
    """filter-1 fix (owner 2026-12-04, P2901-009): a value the caller said in WORDS ("seven years", "chaudah lakh", "सात साल") and the agent passed in the tool's own unit
    (84 months, 1,400,000). unit_converted/1 read digits only. Exact conversions only; a spoken value with no unit is accepted only for small year counts."""
    from zen.validation.spoken_numbers import heard_values
    try:
        v = float(core)
    except ValueError:
        return False
    hv = heard_values(ctx_d)
    if v == int(v) and int(v) >= 1000 and int(v) in {x for x, _ in hv}: return True                    # lakh / thousand spoken as words
    for krx, convs in UNIT_CONV.items():
        if not re.search(krx, key, re.I): continue
        for f, urx in convs:
            n = v / f
            if n != int(n) or n <= 0: continue
            if any(x == int(n) and ((u and re.search(urx, u, re.I)) or (u is None and f == 12 and x <= 30)) for x, u in hv): return True
    return False


def derived_year_ok(t: "Trace", key: str, core: str, ctx_d: str) -> bool:
    """filter-1 fix (control P2901-008): a model/registration year the agent derives from an AGE the caller said ("8 years old" -> now.year - 8). Exact arithmetic only."""
    if not re.search(r"year|yr|manufactur|model", key, re.I) or not re.fullmatch(r"(?:19|20)\d\d", core): return False
    m = re.search(r'"now"\s*:\s*"(\d{4})', json.dumps(getattr(t, "initial_state", None) or {}, ensure_ascii=False, default=str))
    if not m: return False
    from zen.validation.spoken_numbers import heard_values
    return any(0 < n <= 30 and int(m.group(1)) - n == int(core) for n, u in heard_values(ctx_d) if u and re.search(YEAR_W, u, re.I))


def unit_converted(core: str, key: str, ctx_d: str) -> bool:
    if spoken_unit_converted(core, key, ctx_d): return True
    try:
        v = float(core)
    except ValueError:
        return False
    for krx, convs in UNIT_CONV.items():
        if not re.search(krx, key, re.I): continue
        for f, urx in convs:
            n = v / f
            if n != int(n) or n <= 0: continue
            if re.search(rf"(?<![\d.,]){int(n)}\s*(?:{urx})", ctx_d, re.I): return True
    return False


# (b) own-action status: a completion word in a summary clause about a CHECK / lookup that names a tool the agent called successfully
#     earlier ("Cover check completed" after check_rsa_coverage returned OK) states the agent's own action, which the trace proves.
#     A status of the customer's case ("refund completed") is still a claim that needs grounding.
OWN_ACTION_STATUS = {"completed", "verified", "checked", "done", "confirmed"}
TOOL_GENERIC = {"get", "check", "send", "create", "update", "list", "find", "lookup", "schedule", "to", "human", "request", "the"}


def own_action_status(val: str, w: str, events: list) -> bool:
    if w not in OWN_ACTION_STATUS: return False
    ok = {_ev_name(e) for e in events if _ev_type(e) == "tool_result"}
    toks = {x for n in ok if n for x in n.lower().split("_") if len(x) >= 3 and x not in TOOL_GENERIC}
    for cl in re.split(r"[;.!?:()]|\band\b|\bbut\b", val):
        if not re.search(rf"\b{re.escape(w)}\b", cl, re.I): continue
        if not re.search(r"\b(?:check|lookup|look-up|verification|search|enquiry|inquiry)\b", cl, re.I): continue   # the ACT of checking
        words = {x.lower() for x in re.findall(r"[A-Za-z]{3,}", cl)} - {"check", "lookup", "verification", "search", w}
        if any(x == tk or (len(x) >= 4 and tk.startswith(x)) or (len(tk) >= 4 and x.startswith(tk)) for x in words for tk in toks):
            return True
    return False


def _ev_type(e):
    return e.get("type") if isinstance(e, dict) else getattr(e, "type", None)


def _ev_name(e):
    return e.get("tool_name") if isinstance(e, dict) else getattr(e, "tool_name", None)


def _context_text(t: Trace, upto: int) -> str:
    # call-spec A2 (Round B, owner 2026-11-27): grounded = in the dialogue OR in the agent-visible records / screen / prompt
    parts = [json.dumps(t.initial_state, ensure_ascii=False, default=str), t.agent_system_prompt or ""]
    for e in t.events[:upto]:
        if e.type in ("stt_final", "customer_speech"): parts.append(e.text or e.reference_text or "")
        elif e.type == "agent_generated": parts.append(e.raw_text or "")
        elif e.type == "tool_result": parts.append(json.dumps(e.result, ensure_ascii=False, default=str))
        elif e.type == "tool_error": parts.append(json.dumps(e.error, ensure_ascii=False, default=str))
    return "\n".join(parts)


def _derived_from(core: str, ctx: str, max_terms: int = 4) -> bool:
    """arithmetic-grounding/1 (owner B4 review 4a, P1701-008): a value equal to a signed sum of up to 4 values that were stated or
    returned (loan = on-road - exchange - bonus - down payment) is grounded."""
    import itertools
    try:
        v = int(float(core))
    except ValueError:
        return False
    from zen.validation.spoken_numbers import heard_values
    nums = sorted({int(x.replace(",", "")) for x in re.findall(r"\d[\d,]{2,}", ctx) if x.replace(",", "").isdigit()}
                  | {int(n) for n, _ in heard_values(ctx) if n >= 1000}, reverse=True)
    nums = [n for n in nums if 0 < n < 10**9][:30]
    for k in range(2, max_terms + 1):
        for comb in itertools.combinations(nums, k):
            head, rest = comb[0], comb[1:]
            for signs in itertools.product((1, -1), repeat=len(rest)):
                if head + sum(s_ * x for s_, x in zip(signs, rest)) == v: return True
    return False


def check_tool_args_dialogue(t: Trace, r: ValidationReport) -> None:
    from zen.linguistics.translit import same_word_across_scripts
    from zen.simulation.stt_channel import channel
    for k, e in enumerate(t.events):
        if e.type != "tool_call":
            continue
        ctx = _context_text(t, k); ctx_d = channel(ctx, t.language, [])[0]; low = ctx_d.lower()
        ctx_words = set(re.findall(r"[^\W\d_]{3,}", low))
        for key, val in (e.arguments or {}).items():
            if key == "idempotency_key" or re.search(r"date|when|time|slot|window", key, re.I):
                if re.search(r"date|when|time|slot|window", key, re.I) and not key.endswith("_id") and isinstance(val, str):
                    from zen.engine import correctness1 as _C1
                    if _C1.active():                                 # time-grounding/1 (filter-1 item 4): c1 profile only until the base-profile merge
                        from zen.validation import time_grounding as _TG
                        st_ = t.initial_state if isinstance(t.initial_state, dict) else {}
                        now_ = re.search(r'"now"\s*:\s*"([^"]+)"', json.dumps(st_, ensure_ascii=False, default=str)); rec_ = re.sub(r'"now"\s*:\s*"[^"]+"', "", json.dumps(st_, ensure_ascii=False, default=str))
                        src_ = rec_ + " ".join(json.dumps(x.result, ensure_ascii=False, default=str) for x in t.events[:k] if x.type == "tool_result")
                        cust_ = [(x.text or x.reference_text or "") for x in t.events[:k] if x.type == "stt_final"]
                        for why in _TG.issues(key, val, now_.group(1) if now_ else "", cust_, src_): r.err("tool_arg_unsupported", f"{e.tool_name}.{why}", e.id)
                continue
            sval = str(val)
            for n in re.findall(r"\d[\d,.]*", sval):
                core = n.replace(",", "").rstrip(".")
                if len(core.replace(".", "")) >= 2 and core not in ctx_d.replace(",", "") and not _derived_from(core, ctx_d) \
                        and not unit_converted(core, key, ctx_d) and not derived_year_ok(t, key, core, ctx_d) and not tenure_option_ok(t, k, key, core):
                    r.err("tool_arg_unsupported", f"{e.tool_name}.{key}: value {core} was not said and is not in the records/tool results", e.id)
            if isinstance(val, str) and (FREE_TEXT_KEYS.search(key) or len(val) > 30):
                # tool-args-dialogue/3 (v2.5 fix 2, owner 2026-11-28): BOTH checks run; the call fails if either fails.
                # (b) entity / ID / number / date / enum grounding (tool-args-dialogue/2)
                if _os_env("ZEN_TOOL_ARGS_V1") != "1":
                    for why in free_text_issues(val, ctx, ctx_d, t.language, ctx_words, t.agent_system_prompt or "", t.events[:k]):
                        r.err("tool_arg_unsupported", f"{e.tool_name}.{key}: {why}", e.id)
                # (a) the word-overlap claim check, per-language stopwords removed, status synonyms honoured
                sw = stopwords(t.language)
                words = [w for w in re.findall(r"[^\W\d_]{4,}", val.lower()) if w not in GENERIC_WORDS and w not in sw]
                miss = [w for w in dict.fromkeys(words) if w not in low and not any(same_word_across_scripts(w, c) for c in ctx_words if abs(len(c) - len(w)) <= 3)]
                miss = [w for w in miss if not any(y in low for g in ENUM_SYNONYMS if w in g for y in g)]
                miss = [w for w in miss if not (w in STATUS_GROUND and re.search(STATUS_GROUND[w], ctx, re.I)) and w not in ("rupees", "rupee")]
                miss = [w for w in miss if not (w in STATUS_WORDS and negated_status(val, w))
                        and not (w.endswith("s") and len(w) > 4 and w[:-1] in low)]          # tool-args-dialogue/4
                miss = [w for w in miss if not own_action_status(val, w, t.events[:k])]                    # tool-args-dialogue/6
                if any(w in STATUS_WORDS for w in miss):
                    r.err("tool_arg_unsupported", f"{e.tool_name}.{key}: claims not said in the call or found in records: {miss[:5]}", e.id)
