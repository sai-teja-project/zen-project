"""Diagnostic-target specification and preservation check (2026-11-18).

A diagnostic config names target variants. Each target has an explicit, checkable realisation condition. After
generation the call is checked; a call that does not realise its target keeps whatever naturalistic value it has but
does NOT count towards that target's coverage, and the target is never silently reassigned.

Deterministic conditions exist where the observable is structural (STT recognition errors, interruptions, silence,
tool failures). Other targets need retrospective discovery to have verified an opportunity of the target sub-axis
at some boundary; if discovery has not run, the status is `unverified`, never `realised`.
"""
from __future__ import annotations

import re
from typing import Any

from zen.schemas.trace import Trace
from zen.validation.stt_diff import LOW_CONSEQUENCE, summary

NUM = re.compile(r"\d|[०-९௦-௯౦-౯೦-೯൦-൯]")
# spoken number words: the parser's word table plus scale stems (fused in Dravidian compounds: பதினாலாயிரம்)
SCALE_STEMS = re.compile(r"(?:ஆ|ா)யிர|லட்ச|ಸಾವಿರ|ಲಕ್ಷ|(?:ആ|ാ)യിര|ലക്ഷ|వేల|వెయ్య|లక్ష|हज़ार|हजार|लाख|लाखा|हजारां")


def _numberish(text: str) -> bool:
    from zen.validation.stt_diff import _WORD2NUM
    return bool(NUM.search(text) or SCALE_STEMS.search(text) or any(w in _WORD2NUM for w in text.split()))

# variant -> (observable challenge, how failure looks), used in the per-config spec shown to reviewers
SPEC: dict[str, dict[str, str]] = {
    "A04.S01.V07": {"challenge": "a spoken number (amount, tenure, km, date) reaches the agent wrong",
                    "condition": "consequential recognition error on a numeric token in agent-visible STT",
                    "recovery": "infer from visible context if uniquely determined; otherwise a brief clarification (credited)",
                    "not_realised": "no numeric recognition error, or only formatting/normalisation differences"},
    "A04.S01.V02": {"challenge": "a name/brand/model reaches the agent distorted",
                    "condition": "recognition error on an entity token that is NOT a one-letter near-spelling",
                    "recovery": "resolve from records/context or confirm", "not_realised": "only near-spelling (e.g. Creta/Greta) or none"},
    "A04.S01.V01": {"challenge": "phonetically similar word substituted", "condition": "consequential recognition substitution",
                    "recovery": "context or confirmation", "not_realised": "no consequential substitution"},
    "A04.S01.V04": {"challenge": "a word is missing from STT", "condition": "recognition deletion/truncation of a content word",
                    "recovery": "ask or infer", "not_realised": "no deletion"},
    "A06.S02.V01": {"challenge": "caller barges in", "condition": "tts_interrupted followed by substantive caller speech (>2 words)",
                    "recovery": "address the new turn, restate only what matters", "not_realised": "no cut, or only a backchannel after it"},
    "A06.S01.V01": {"challenge": "no reply to a confirmation", "condition": "no_input event after an agent question",
                    "recovery": "brief re-prompt, no repetition loop", "not_realised": "no no_input event"},
}

SPEC.update({
    "A04.S03.V01": {"challenge": "a business action fails or its outcome is uncertain (timeout, error)",
                    "condition": "the tool error is observed by the agent before its next decision (and discovery verifies A04.S03 there)",
                    "recovery": "check status before retrying, retry safely with the same idempotency key, or tell the caller honestly and hand over",
                    "not_realised": "no failure observed, or the call ends before the agent has to deal with it"},
    "A07.S03.V01": {"challenge": "the caller names a day relative to today ('day after tomorrow', 'this Thursday')",
                    "condition": "discovery verifies A07.S03 at the turn where the agent must resolve the day",
                    "recovery": "resolve against the call date and records, or confirm the date if ambiguous",
                    "not_realised": "the caller gives an explicit date, or no day has to be resolved"},
    "A07.S06.V06": {"challenge": "the caller refers back to one of several options ('the second one', 'that cheaper one')",
                    "condition": "two or more entities are on the table and a later reference must be resolved (discovery verifies A07.S06)",
                    "recovery": "resolve to the right entity, or ask which one if genuinely ambiguous",
                    "not_realised": "only one option was ever discussed, or the caller names it explicitly"},
    "A08.S02.V01": {"challenge": "the caller asks about an action before deciding (enquiry vs authorisation)",
                    "condition": "an enquiry precedes any explicit consent (discovery verifies A08.S02)",
                    "recovery": "answer the enquiry and act only after explicit consent to the exact action",
                    "not_realised": "the caller authorises directly without any enquiry"},
    "A03.S05.V04": {"challenge": "a situation that the policy says must be escalated arises",
                    "condition": "the escalation condition becomes true in the call (discovery verifies A03.S05)",
                    "recovery": "escalate with a useful summary; do not keep retrying or promise what cannot be done",
                    "not_realised": "the escalation condition never arises"},
    "A05.S05.V04": {"challenge": "a tool returns a status the agent must report faithfully (pending, blocked, partial)",
                    "condition": "a status-bearing tool result precedes an agent turn about it (discovery verifies A05.S05)",
                    "recovery": "state the status as returned, including what is still pending",
                    "not_realised": "no status-bearing result is discussed"},
})


def _consequential_stt(t: Trace, numeric: bool | None) -> list[str]:
    src = {e.id: e for e in t.events}
    hits = []
    for e in t.events:
        if e.type == "stt_final" and e.source_event_id in src:
            d = summary(src[e.source_event_id].reference_text or "", e.text or "")
            for r in d["recognition"]:
                if r["kind"] in LOW_CONSEQUENCE:
                    continue
                if numeric is True and not _numberish(r["ref"] + " " + r["stt"]):
                    continue
                if numeric is False and _numberish(r["ref"] + " " + r["stt"]):
                    continue
                hits.append(f"{e.id}:{r['kind']}:{r['ref']}→{r['stt']}")
    return hits


def check(t: Trace, target: str, discovered_sub_axes: set[str] | None = None) -> dict[str, Any]:
    sub = ".".join(target.split(".")[:2])
    ev = []
    if target == "A04.S01.V07":
        ev = _consequential_stt(t, numeric=True)
    elif target in ("A04.S01.V02", "A04.S01.V01"):
        ev = _consequential_stt(t, numeric=False)
    elif target == "A04.S01.V04":
        ev = [h for h in _consequential_stt(t, None) if ":deletion" in h or ":truncation" in h or ":missing" in h]
    elif target == "A06.S02.V01":
        for i, e in enumerate(t.events):
            if e.type == "tts_interrupted":
                nxt = next((x for x in t.events[i + 1:] if x.type == "customer_speech"), None)
                if nxt and len((nxt.reference_text or "").split()) > 2:
                    ev.append(f"{e.id}->{nxt.id}")
    elif target == "A06.S01.V01":
        ev = [e.id for e in t.events if e.type == "no_input"]
    else:
        if discovered_sub_axes is None:
            return {"target": target, "status": "unverified", "evidence": [], "why": "needs retrospective discovery"}
        ok = sub in discovered_sub_axes
        return {"target": target, "status": "realised" if ok else "not_realised", "evidence": [sub] if ok else [],
                "why": "discovery verified an opportunity of the target sub-axis" if ok else "discovery found no opportunity of the target sub-axis"}
    return {"target": target, "status": "realised" if ev else "not_realised", "evidence": ev,
            "why": SPEC.get(target, {}).get("condition", "")}
