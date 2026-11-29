"""Authorized business execution and argument provenance (2026-11-20, from Q1 integrity defects).
A tool call that SUCCEEDS is not thereby AUTHORIZED. These checks are deterministic and fail closed:
  unauthorized_pre_call_mutation  a mutating tool executed before the customer has spoken (pre-call phase or before the
                                  first customer utterance). Read-only pre-call lookups remain legitimate.
  action_without_consent          a confirmation-gated mutation executed with no customer utterance at all before it
                                  (chronological prerequisite; finer consent semantics stay with check_consent/review)
  argument_private_leak           a free-text tool argument (summary, description, notes) contains a customer-private
                                  term the agent never had access to (not in prompt, transcripts, tool results)
Regression fixtures: Q1 SYN-414605FD/A (E8, E10) and SIT-COMPLAINT-01/A (E23)."""
from __future__ import annotations

import json
import re
from typing import Any

from zen.registries.domain import load_tools
from zen.schemas.trace import Trace

STOP = set("the and for with that this from have has had was were are not but his her him she they them their you your "
           "only about into over very more most some such than then when what which will would could should also just "
           "customer agent call caller car vehicle".split())
FREE_TEXT_KEYS = ("summary", "description", "notes", "note", "reason", "message", "details", "comment")


WEEKDAY = {"monday": "सोमवार", "tuesday": "मंगलवार", "wednesday": "बुधवार", "thursday": "गुरुवार", "friday": "शुक्रवार",
           "saturday": "शनिवार", "sunday": "रविवार"}
_CANON = {**{k: k for k in WEEKDAY}, **{v: k for k, v in WEEKDAY.items()}, "इतवार": "sunday", "वीरवार": "thursday",
          "बृहस्पतिवार": "thursday"}


def _terms(text: str) -> set[str]:
    """Cross-lingual CHECKABLE facts only (translation-safe): weekdays (en/hi), numbers (incl. Hindi number words),
    and Latin-script proper names / identifiers. Free-text paraphrase is left to the semantic review."""
    from zen.validation.spoken_numbers import spoken_values
    t = text or ""; low = t.lower(); out = set()
    for w, c in _CANON.items():
        if w in low:
            out.add("day:" + c)
    out |= {f"num:{v}" for v, _ in spoken_values(t) if v >= 10}
    out |= {f"num:{int(x.replace(',', ''))}" for x in re.findall(r"\b\d[\d,]{1,}\b", t)}
    out |= {"id:" + x.lower() for x in re.findall(r"\b[A-Z]{2,}[-\d][A-Z\d-]{2,}\b", t)}
    return out


def _free_text(args: Any) -> str:
    out = []
    def walk(v, k=""):
        if isinstance(v, dict):
            for kk, vv in v.items(): walk(vv, kk)
        elif isinstance(v, list):
            for x in v: walk(x, k)
        elif isinstance(v, str) and any(f in k.lower() for f in FREE_TEXT_KEYS):
            out.append(v)
    walk(args or {})
    return " ".join(out)


def check_authorization(t: Trace, r: Any, customer_private: str = "") -> None:
    from zen.validation.validators import visible_before, visible_ids
    tools = load_tools(t.domain)
    spoke = False
    private = _terms(customer_private) | _terms(_situation_private(t))
    for i, e in enumerate(t.events):
        if e.type == "customer_speech":
            spoke = True
        if e.type != "tool_call":
            continue
        spec = tools.get(e.tool_name or "")
        if spec and spec.mutating and (e.phase == "pre_call" or not spoke):
            r.err("unauthorized_pre_call_mutation", f"{e.tool_name} mutates business state before the customer has spoken", e.id)
        elif spec and spec.mutating and spec.requires_confirmation and not spoke:
            r.err("action_without_consent", f"{e.tool_name} is confirmation-gated and no customer utterance precedes it", e.id)
        ft = _free_text(e.arguments)
        if ft and private:
            _v = visible_before(t, i)
            vis = _terms(_v) | visible_ids(_v)       # fix 2026-11-22: ids seen in (lowercased) tool results count as visible
            import os as _os
            if _os.environ.get("ZEN_VALIDATOR_FIX") == "1":       # the call date in the agent's own instructions is visible
                vis = vis | {f"num:{int(x)}" for d in re.findall(r"Current date and time: (\d{4}-\d\d-\d\d)", t.agent_system_prompt) for x in d.split("-")}
            leaked = sorted((_terms(ft) & private) - vis)
            if leaked:
                r.err("argument_private_leak", f"{e.tool_name} argument uses customer-private terms never available to the agent: {leaked[:6]}", e.id)


def _situation_private(t: Trace) -> str:
    """Customer-private context of a simulated call (situation customer view), when the trace came from a situation."""
    try:
        from zen.simulation.situation import customer_view, load, situations_dir
        sid = t.provenance.config_id.removeprefix("SIT-")
        p = situations_dir() / f"{sid}.yaml"
        return json.dumps(customer_view(load(p)), ensure_ascii=False) if p.exists() else ""
    except Exception:  # noqa: BLE001  non-simulation traces have no situation
        return ""
