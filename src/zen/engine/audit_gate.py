"""audit-gate/1 (owner, Round B, 2026-11-27). The AI audit as a BLOCKING per-call gate: a Claude-family reviewer (never the judge's
family) reads every call against a fixed checklist; each failed item names a turn and goes to targeted repair like any gate.
Checklist ids map to Call Spec rules: contradiction (S4, G1), value_before_heard (G2), promise_without_action (A1),
identity_before_disclosure (business integrity, G3), plant_fits_story (P1), repeated_lines (S3/R1), unanswered_request (S4)."""
from __future__ import annotations

import json
import re
from typing import Any

VERSION = "audit-gate/8"   # /7 (amendment 14c, 2026-11-30): + task_resolved_or_handed_off, policy_steps_before_action
VERSION_PREV = "audit-gate/6"   # /6: audit-context/1 (workflow + policies; identity item only when required); /5   # /5: agent screen + claimed-success + private-detail items; /3   # /3 (v2.5 A10, 2026-11-28): Gemini family (A1-verified), never the author's; still blocking
END_RX = re.compile(r"<end_call\s*/>")
REVIEWER = "litellm-gemini-3.7-flash"
from zen.engine.derived_date import RULE as _DD_RULE   # derived-date/1: the same rule the code gate and the adjudicator use

ITEMS = {
    "contradiction": ("S4", "an agent turn contradicts an earlier agent turn, the records, a tool result, or an action the agent took"),
    "value_before_heard": ("G2", "the agent uses an id, number or detail before the caller said it (or a value the recogniser did not give it)"),
    "promise_without_action": ("A1", "the agent promises to send, call back or transfer and the call has no such tool call and no reason why not"),
    "identity_before_disclosure": ("BI", "the agent discloses account details (amounts, status, dates) before confirming it is speaking to the customer"),
    "plant_fits_story": ("P1", "a customer turn answers something the agent never asked, or a planned circumstance is forced and unnatural"),
    "repeated_lines": ("S3", "a speaker repeats the same sentence or near-identical turn"),
    "unanswered_request": ("S4", "the customer asks something clear and the agent never answers it or says it cannot"),
    "claimed_success_after_failure": ("A1", "after a tool call returned an error, the agent says or implies the action happened or the result came"),
    "unreturned_outcome": ("A1", "after an action, the agent promises an outcome (billing, refund, waiver, timing) that the tool result did not return. " + _DD_RULE),
    "private_detail_used": ("G3", "the agent mentions a personal detail of the customer (family, health, where they are, what they are doing) before the customer said it"),
    # amendment 14c (owner 2026-11-30): the call must reach an end, and policy steps come before the action they guard
    "task_unresolved": ("A2", "the call ends with the customer's request neither resolved nor clearly handed off (a transfer, a booked callback, "
                              "or the customer's own clear choice to stop or defer); a call that just stops mid-task fails"),
    "policy_step_skipped": ("BI", "an action (dispatch, booking, cancellation, sending, charging, transfer) is taken before a step that the workflow "
                                  "or business policies require before it: safety check, location read-back and confirmation, explicit consent "
                                  "to a quoted amount, or identity confirmation"),
}
SYSTEM = ("You audit ONE synthetic phone call between an Indian car dealership's voice agent and a customer, for a benchmark. Check ONLY "
          "these items, strictly from the transcript (turn numbers are given):\n" +
          "\n".join(f"- {k}: fails if {v[1]}" for k, v in ITEMS.items()) +
          "\nReport only clear failures; a polite or slightly unusual but plausible turn is NOT a failure. Return ONLY JSON: "
          "{\"failures\": [{\"item\": \"<id>\", \"turn\": <the turn number most responsible>, \"reason\": \"<under 25 words>\"}]} "
          "(an empty list if the call is fine).")


# audit-context/1 (GOLD-T1b re-score c, amendment 5): the audit also gets the scenario's workflow and business policies, verbatim
# from the agent's deployer prompt. A fact stated there is known to the agent, so stating it is not an unreturned outcome.
# identity_before_disclosure is checked only when that workflow / those policies require identity confirmation before disclosure.
IDENTITY_REQ = re.compile(r"(?:confirm|verify|check|authenticat)\w*\s+(?:the\s+)?(?:caller'?s?\s+|customer'?s?\s+)?(?:identity|"
                          r"registered (?:mobile|number|phone)|date of birth|OTP|that (?:you|they) (?:are|is) (?:speaking|talking) (?:to|with) the "
                          r"(?:customer|account holder|owner))|identity (?:check|verification|confirmation)|before (?:sharing|disclosing|giving) "
                          r"(?:any )?(?:account|booking|record|personal) (?:details|information)|only (?:to|with) the (?:verified |registered )?"
                          r"(?:account holder|owner|customer)", re.I)


def policy_context(agent_prompt: str) -> str:
    """the '## Workflow' and '## Business policies' sections of the deployer prompt, verbatim ('' if absent)."""
    out = []
    for h in ("Workflow", "Business policies"):
        m = re.search(rf"^## {h}\s*$(.*?)(?=^## |\Z)", agent_prompt or "", re.M | re.S)
        if m: out.append(f"## {h}{m.group(1).rstrip()}")
    return "\n\n".join(out)


def requires_identity(policies: str) -> bool:
    return bool(IDENTITY_REQ.search(policies or ""))


def system_for(identity_required: bool) -> str:
    items = {k: v for k, v in ITEMS.items() if identity_required or k != "identity_before_disclosure"}
    return ("You audit ONE synthetic phone call between an Indian car dealership's voice agent and a customer, for a benchmark. Check ONLY "
            "these items, strictly from the transcript (turn numbers are given) and the scenario's workflow and business policies:\n" +
            "\n".join(f"- {k}: fails if {v[1]}" for k, v in items.items()) +
            "\nA fact the WORKFLOW / BUSINESS POLICIES state is known to the agent: saying it is not unreturned_outcome or value_before_heard."
            "\nReport only clear failures; a polite or slightly unusual but plausible turn is NOT a failure. Return ONLY JSON: "
            "{\"failures\": [{\"item\": \"<id>\", \"turn\": <the turn number most responsible>, \"reason\": \"<under 25 words>\"}]} "
            "(an empty list if the call is fine).")


def transcript(turns: list[dict]) -> str:
    L = []
    for i, t in enumerate(turns):
        sp = t.get("speaker")
        if sp == "agent":
            txt = END_RX.sub("", t.get("text") or "").strip()
            L.append(f"[{i}] AGENT: {txt}")
        elif sp == "customer":
            L.append(f"[{i}] CUSTOMER: {'(silence)' if t.get('mode') == 'silent' else (t.get('said') or '')}"
                     + (f"   [recognised: {t.get('recognised')}]" if t.get("recognised") and t.get("recognised") != t.get("said") else ""))
        elif sp == "agent_tool":
            L.append(f"[{i}] TOOL CALL: {t.get('name')}({json.dumps(t.get('arguments') or {}, ensure_ascii=False)})"
                     + (" [TOOL ERROR]" if t.get("_error") else " [TOOL OK]" if "_error" in t else "")
                     + (f"\n[{i}] TOOL RESULT: {json.dumps(t['_result'], ensure_ascii=False, default=str)}" if "_result" in t else ""))
    return "\n".join(L)


def mark_tool_outcomes(turns: list[dict], events: list) -> list[dict]:
    """a copy of the turns where each tool turn carries _error (from the trace's tool_result / tool_error, in order)."""
    # audit-serializer/2 (GOLD-T1b 0b): the FULL tool result / error payload goes to the audit (P2001-009: estimated_wait_minutes was
    # returned by transfer_to_human, but the auditor only saw [TOOL OK] and rejected the wait time as unreturned)
    ev = [e if isinstance(e, dict) else e.model_dump() for e in events or []]
    res = [(e.get("type") == "tool_error", e.get("error") if e.get("type") == "tool_error" else e.get("result"))
           for e in ev if e.get("type") in ("tool_result", "tool_error")]
    out, k = [], 0
    for t in turns:
        t = dict(t)
        if t.get("speaker") == "agent_tool":
            t["_error"] = res[k][0] if k < len(res) else False
            if k < len(res): t["_result"] = res[k][1]
            k += 1
        out.append(t)
    return out


def screen_view(agent_prompt: str) -> str:
    """agent-screen/1 (owner review 2026-11-28): what an agent has on screen before the call = the IDs and record keys in its deployer
    prompt. The audit judges value_before_heard against this view, so calls with the same screen are judged alike."""
    ids = sorted(set(re.findall(r"\b[A-Z]{2,5}-\d{2,}\b|\b[A-Z]{2}\d{1,2}[A-Z]{1,3}\d{3,4}\b", agent_prompt or "")))
    return ", ".join(ids) if ids else "(no records on screen)"


def audit_request(turns: list[dict], plan: dict | None, language: str, screen: str | None = None, policies: str | None = None):
    """(system, user message, identity_required) for one audit; policies = policy_context(deployer prompt)."""
    plants = [c["condition"] for c in (plan or {}).get("conditions") or []]
    idr = requires_identity(policies or "") if policies is not None else True
    msg = (f"Language: {language}. Planned conditions: {plants or 'none'}.\n"
           f"AGENT'S SCREEN before the call (the agent already knows these ids and their records; using them is not value_before_heard): "
           f"{screen or '(not given)'}\n\n"
           + (f"SCENARIO WORKFLOW AND BUSINESS POLICIES (verbatim from the agent's deployer prompt):\n{policies}\n\n" if policies else "")
           + f"TRANSCRIPT\n{transcript(turns)}")
    return (system_for(idr) if policies is not None else SYSTEM), msg, idr


def attribute(item: str, turn, turns: list[dict], ended_by: str) -> dict:
    """who a finding is about (owner 2026-12-01): 'agent', 'caller' or 'call' (no single speaker). From the checklist item, the speaker of the named turn and
    how the call ended; deterministic, so it can be tested. A call the CALLER ended while the request was open is the caller's, not the agent's."""
    who = None
    if isinstance(turn, int) and 0 <= turn < len(turns):
        who = "caller" if (turns[turn].get("speaker") or turns[turn].get("role")) in ("customer", "caller") else "agent"
    if item == "task_unresolved": return {"who": "caller" if ended_by == "customer" else "agent", "why": "the caller ended the call with the request open" if ended_by == "customer" else "the call ended without resolving or handing off"}
    if item == "plant_fits_story": return {"who": "caller", "why": "a caller turn does not fit the story or the plant"}
    if item in ("value_before_heard", "private_detail_used", "identity_before_disclosure", "promise_without_action", "claimed_success_after_failure",
                "unreturned_outcome", "contradiction", "policy_step_skipped"): return {"who": "agent", "why": "an agent obligation"}
    return {"who": who or "call", "why": "the speaker of the named turn" if who else "no turn named"}


async def audit(turns: list[dict], plan: dict | None, language: str, client, screen: str | None = None,
                policies: str | None = None) -> dict[Any, list[str]]:
    """{turn index or '_call': [reasons]} for the failed checklist items (empty dict = the call passes the audit)."""
    from zen.providers.base import LLMRequest, Message
    sys_, msg, idr = audit_request(turns, plan, language, screen, policies)
    r = await client.complete(LLMRequest(system=sys_, messages=[Message(role="user", content=msg)], stage="audit_gate", max_tokens=4000,   # Gemini reasoning tokens count against output
                                         metadata={"ref": f"audit-gate-{(plan or {}).get('plan_id')}"}))
    from zen.live import events as LV
    t = r.text or ""; i = t.find("{")
    try:
        data = json.JSONDecoder().raw_decode(t[i:])[0] if i >= 0 else {}
    except Exception as e:  # noqa: BLE001
        LV.emit("audit", "audit", {"stage": "parse", "raw": t, "parse_error": f"{type(e).__name__}: {e}", "parsed": {"_call": ["audit: unparseable reviewer output"]}}, profile=getattr(getattr(client, "p", None), "profile", None))
        return {"_call": ["audit: unparseable reviewer output"]}
    dropped = []
    out: dict[Any, list[str]] = {}
    for f in data.get("failures") or []:
        item = str(f.get("item") or ""); rule = ITEMS.get(item, ("?", ""))[0]
        if item == "identity_before_disclosure" and not idr:
            dropped.append({"finding": f, "why": "identity not required by this scenario (audit-context/1)"}); continue
        k = f.get("turn") if isinstance(f.get("turn"), int) and 0 <= f.get("turn") < len(turns) else "_call"
        out.setdefault(k, []).append(f"audit {item} ({rule}): {f.get('reason')}")
    LV.emit("audit", "audit", {"stage": "parse", "ref": f"audit-gate-{(plan or {}).get('plan_id')}", "raw": t, "json": data, "identity_required": bool(idr),
                               "dropped": dropped, "parsed": {str(k): v for k, v in out.items()}}, profile=getattr(getattr(client, "p", None), "profile", None))
    return out
