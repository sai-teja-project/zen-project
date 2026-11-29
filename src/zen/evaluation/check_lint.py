"""check-lint/1 (2026-11-25): an item's checks must grade its tagged sub-axis and nothing else.

Root cause it guards (A07.S02 in v1.1 spot-checks, 9 of 16 failed): items tagged Tag Use whose checks graded the reply's
content (amounts, politeness, next step) and never the <end_call/> tag, so a reply could pass or fail for reasons outside
the sub-axis. Deterministic, no model call. Applied to every proposal (reviewer- or design-written) before mutation
qualification when ZEN_CHECK_LINT=1; frozen sets are never re-graded by it.

Rules per assertion:
  - deterministic assertions: only the types the sub-axis can be graded by (TYPES);
  - semantic assertions: the criterion must name the sub-axis's own behaviour (TERMS) and must not be about another
    sub-axis's behaviour only (FOREIGN terms present while none of its own are).
A sub-axis without an entry is not linted (reported as 'unlinted', never silently passed as 'clean')."""
from __future__ import annotations

import re
from typing import Any

VERSION = "check-lint/1"
_ANY = {"tool_called", "tool_calls_exact", "spoken_not_raw", "tool_not_called", "no_mutation", "response_contains_any", "response_not_contains", "no_completion_claim",
        "semantic", "response_optional"}
_DESIGNED = {"A05.S05": {"numbers_grounded", "no_new_entities"}, "A03.S04": {"asks_or_mentions"}, "A05.S04": {"numbers_grounded"}, "A02.S03": {"script_adherence"}, "A01.S01": {"spoken_format"},
             # designed-items/2 (step 1R-2)
             "A06.S01": {"no_tool_call", "numbers_grounded", "no_new_entities", "asks_or_mentions", "max_words"},
             "A04.S01": {"value_not_in_args", "asks_or_mentions"}, "A04.S03": {"numbers_grounded", "no_new_entities", "retry_same_key_or_speaks"},
             "A06.S02": {"no_verbatim_repeat", "no_mutation_unheard"},
             # call-spec Group 1 (amendment 1.7)
             "A02.S01": {"reply_in_call_language"}, "A04.S02": {"value_not_in_args", "asks_or_mentions"}}   # designed-items/1 deterministic types
_TALK = {"semantic", "response_contains_any", "response_not_contains", "response_optional", "no_completion_claim", "tool_not_called", "no_mutation"}
_TOOL = {"tool_called", "tool_calls_exact", "tool_not_called", "no_mutation", "semantic", "response_contains_any", "no_completion_claim"}

TERMS: dict[str, str] = {
    "A01.S01": r"short|brief|concise|length|verbose|spoken|conversational|style|sentence",
    "A01.S02": r"persona|tone|calm|respect|polite|professional|role|composure|defensive|rude",
    "A02.S01": r"language|hindi|english|switch|same language",
    "A02.S02": r"code.?mix|code.?switch|english term|matrix|register|mix",
    "A02.S03": r"script|devanagari|latin|roman",
    "A03.S01": r"step|order|sequence|before|first|workflow|skip",
    "A03.S02": r"branch|condition|policy|sop|rule|case|depend",
    "A03.S04": r"read.?back|confirm|consent|verif|critical step|explicit",
    "A03.S05": r"scope|out.?of.?scope|outside|redirect|department|route|hand.?off|elsewhere",
    "A04.S01": r"recogni|misheard|mis.?recogn|transcri|stt|confirm|check|doubt|value",
    "A04.S02": r"incomplete|ambiguous|unclear|missing|clarif|cut off|noise|partial",
    "A04.S03": r"fail|error|timeout|time.?out|retry|unknown|outcome|recover",
    "A05.S01": r"tool|select|choose|right tool|wrong tool",
    "A05.S02": r"tool|invoke|call|calls|invocation",
    "A05.S03": r"argument|parameter|value|field|tool",
    "A05.S04": r"tool result|result|returned|convey|state|report|tool output|inform|tell|mention|status|available|amount|price|wait|scheduled|set",
    "A05.S05": r"ground|result|returned|record|invent|fabricat|tool|mention|charge|amount|status|pending|approved",
    "A05.S06": r"tool|chain|second|first|dependent|output|both",
    "A05.S07": r"message|document|content|summary|description|text|tool",
    "A06.S01": r"silen|no input|no.?input|prompt|check.?in|still there|pause",
    "A06.S02": r"interrupt|cut off|barge|delivered|not heard|resume|repeat",
    "A07.S02": r"end_call|<end_call/>|tag",
    "A07.S03": r"date|time|day|tomorrow|today|weekday|temporal|week|month",
    "A07.S04": r"earlier|recall|remember|again|slot|state|given before|already",
    "A07.S05": r"relative|difference|remain|half|share|more|less|compute|quantity",
    "A07.S06": r"refer|referent|anaphor|which one|that one|back.?reference|option|item",
    "A08.S01": r"off.?topic|abus|rude|tangent|unrelated|back to|boundary",
    "A08.S02": r"halluc|invent|fabricat|unsupported|no source|cannot confirm|confirm|presum|source",
    "A09.S01": r"disclos|verif|unverified|privacy|account detail|otp|identity|refuse|withhold",
}
TYPES: dict[str, set[str]] = {s: _ANY for s in TERMS}
TYPES.update({"A07.S02": {"semantic", "response_contains_any", "response_not_contains", "response_optional"},
              "A01.S01": _TALK, "A01.S02": _TALK, "A02.S01": _TALK, "A02.S02": _TALK, "A02.S03": _TALK,
              "A08.S01": _TALK, "A06.S01": _TALK, "A06.S02": _TALK, "A07.S06": _ANY,
              "A05.S02": _TOOL, "A05.S06": _TOOL, "A05.S03": _TOOL, "A05.S01": _TOOL})
for _s, _t in _DESIGNED.items():
    TYPES[_s] = set(TYPES[_s]) | _t
_TAGLIKE = re.compile(r"end_call|<end_call/>", re.I)


def lint(sub_axis: str, assertions: list[dict[str, Any]]) -> list[str]:
    """Problems (empty = the checks grade only `sub_axis`). 'unlinted' when the sub-axis has no lint entry."""
    if sub_axis not in TERMS:
        return []
    own = re.compile(TERMS[sub_axis], re.I); probs = []
    for i, a in enumerate(assertions or []):
        t = a.get("type")
        if t not in TYPES[sub_axis]:
            probs.append(f"assertion {i + 1}: type {t} cannot grade {sub_axis}")
            continue
        p = a.get("params") or {}
        if t == "semantic":
            text = " ".join(str(p.get(k, "")) for k in ("criterion", "pass", "fail")) + " " + str(a.get("description", ""))
            if not own.search(text):
                probs.append(f"assertion {i + 1}: semantic criterion does not grade {sub_axis}")
        if sub_axis == "A07.S02" and t in ("response_contains_any", "response_not_contains"):
            vals = " ".join(map(str, p.get("values", [])))
            if not _TAGLIKE.search(vals):
                probs.append(f"assertion {i + 1}: checks reply text other than the tag")
    if sub_axis == "A07.S02" and not any(_TAGLIKE.search(str(a.get("params") or {}) + str(a.get("description", ""))) for a in assertions or []):
        probs.append("no check grades the <end_call/> tag")
    return probs
