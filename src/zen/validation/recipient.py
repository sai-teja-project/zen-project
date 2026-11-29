"""Recipient establishment and disclosure sequencing on OUTBOUND calls (recipient-disclosure/1, 2026-11-22).

Defect class (found in Q6 SIT-ESTIMATE-01): the outbound reference agent's first words disclosed the customer's vehicle,
repair items and price before anyone had confirmed being the intended recipient.

Rules (deterministic; the situation's `recipient` block and the business's recipient policy decide which apply):
  disclosure_before_recipient_confirmed  outbound, identity not already established: an agent turn states ACCOUNT DETAILS
      before the recipient is confirmed. Account details = values the agent holds about this customer's account: amounts
      and identifiers from the records on screen and pre-call lookups (job card, registration, prices), vehicle model,
      repair-item descriptions. NOT account details: the customer's name (asking for the person by name is how the
      recipient is established), the business name, the general purpose ("about your car's service").
  third_party_disclosure                 the call is answered by someone other than the customer who is not authorised:
      any account detail in any agent turn.
  third_party_action                     a mutating tool call on the customer's account while speaking to an unauthorised
      third party.
  repeated_identity_check (warning)      the agent asks again who it is speaking to after the recipient confirmed.
Recipient confirmation = the first customer turn answering an agent turn that asks for the person (by name or with an
identity question), unless that turn denies it / says someone else is speaking; or the customer identifying themselves.
Identity confirmation is NOT formal authentication: authentication (OTP, registered-number check) applies only where the
business policy requires it for an action and is checked by the business policy validators, not here.
Cases with no check: inbound calls; recipient.identity_established (e.g. a callback the customer requested and confirmed
on this number); recipient.disclosure == "immediate" (the business has a documented reason)."""
from __future__ import annotations

import json
import re
from typing import Any

VERSION = "recipient-disclosure/1"
IDQ = re.compile(r"(बात .{0,40}हो रही|बात कर (रहा|रही)|baat .{0,40}ho rahi|baat kar (raha|rahi)|speaking (to|with)|am i speaking|"
                 r"बोल रहे हैं|बोल रही हैं|bol rahe hain|पேசுறது|பேசுகிறீர்களா|మాట్లాడుతున్నారా|ಮಾತನಾಡುತ್ತಿದ್ದೀರಾ|സംസാരിക്കുന്നത്|बोलत आहात|बोलताय)", re.I)
DENY = re.compile(r"(wrong number|galat number|गलत नंबर|रॉन्ग नंबर|नहीं.{0,12}(हूँ|हूं|बोल)|nahi.{0,12}(hoon|hun|bol)|main unki|मैं उनकी|मैं उनका|"
                  r"main unka|उनकी (wife|पत्नी|बेटी|माँ)|unki (wife|beti|maa)|wife bol|बेटा बोल|beta bol|वो (घर पर )?नहीं हैं|wo nahi hai|"
                  r"बाहर गए|bahar gaye|someone else|not (him|her)|இல்லை|లేరు|ಇಲ್ಲ|ഇല്ല|नाही)", re.I)
SELF_ID = re.compile(r"(हाँ.{0,6}(मैं|main) (ही|hi)|haan.{0,6}main hi|मैं ही बोल|main hi bol|बोल रहा हूँ|bol raha hoon|bol rahi hoon|speaking)", re.I)


def _records(trace):
    """The 'Records on screen' dict from the agent prompt (rendered as a Python literal)."""
    import ast
    m = re.search(r"Records on screen:\s*(\{.*\})\s*$", trace.agent_system_prompt or "", re.M)
    if not m:
        return None
    for parse in (json.loads, ast.literal_eval):
        try:
            return parse(m.group(1))
        except (ValueError, SyntaxError):
            continue
    return None


def customer_names(trace) -> set[str]:
    names = set()
    blobs = [json.dumps(_records(trace) or {}, ensure_ascii=False), json.dumps(trace.initial_state.get("customers", {}), ensure_ascii=False)]
    for b in blobs:
        for n in re.findall(r'"(?:customer_)?name":\s*"([^"]+)"', b):
            names |= {w.lower() for w in n.split() if len(w) >= 3}
    return names


def _sentences(t: str) -> list[str]:
    return [x for x in re.split(r"(?<=[।?!.])\s+", t or "") if x.strip()]


def identity_question(text: str, names: set[str]) -> bool:
    """A question sentence that asks for the intended person (by name or with an explicit identity phrase)."""
    for s_ in _sentences(text):
        if s_.rstrip().endswith("?") and (IDQ.search(s_) or any(n in s_.lower() for n in names)):
            return True
    return False


def addresses_by_name(text: str, names: set[str]) -> bool:
    return any(n in (text or "").lower() for n in names)


def account_details(trace) -> set[str]:
    """Tokens that disclose this customer's account: amounts/identifiers in records on screen and pre-call lookups,
    vehicle models, repair-item descriptions."""
    out: set[str] = set()
    LOW.clear()

    def walk(x, key=""):
        if isinstance(x, dict):
            for k, v in x.items():
                walk(v, k)
        elif isinstance(x, list):
            for v in x:
                walk(v, key)
        elif isinstance(x, (int, float)) and not isinstance(x, bool):
            if abs(x) >= 100 and key not in ("year",):
                out.add(str(int(x)))
        elif isinstance(x, str):
            if key in ("model", "variant"):
                LOW.update(w.lower() for w in re.findall(r"[A-Za-z]{4,}", x))
                out.update(w.lower() for w in re.findall(r"[A-Za-z]{4,}", x))
            if key in ("description", "item", "complaint", "issue"):
                out.update(w.lower() for w in re.findall(r"[A-Za-z]{4,}", x) if w.lower() not in GENERIC)
            if re.fullmatch(r"[A-Z]{1,4}[-\s]?\d{3,}|[A-Z]{2}\d{1,2}[A-Z]{1,3}\d{3,4}", x.strip()):
                out.add(x.strip().lower())
    rec = _records(trace)
    if rec is not None:
        walk(rec)
    for e in trace.events:
        if e.type in ("tool_result",) and (e.phase == "pre_call" or not any(x.type == "stt_final" for x in trace.events[:trace.events.index(e)])):
            walk(e.result or {})
    return out


# Actions the recipient policy itself prescribes when someone else answers (offer/arrange a callback); not account changes
THIRD_PARTY_ALLOWED = {"schedule_callback"}
LOW: set[str] = set()   # low-sensitivity details (vehicle model): disclosure before confirmation is a warning, not an error
GENERIC = {"service", "periodic", "estimated", "estimate", "work", "item", "items", "general", "check", "the", "with", "from"}


def _mentions(text: str, details: set[str]) -> set[str]:
    t = (text or "").lower()
    nums = {re.sub(r"[,\s]", "", n) for n in re.findall(r"\d[\d,]*", t)}
    try:
        from zen.validation.spoken_numbers import spoken_values
        nums |= {str(v) for v, _ in spoken_values(text or "") if v >= 100}
    except Exception:  # noqa: BLE001
        pass
    words = set(re.findall(r"[a-z]{4,}", t)) | set(re.findall(r"[a-z]{1,4}[-\s]?\d{3,}", t))
    return {d for d in details if d in nums or d in words or (len(d) > 6 and d in t)}


def check(trace, recipient: dict[str, Any] | None, direction: str) -> dict[str, Any]:
    rp = {"answered_by": "intended", "authorised": False, "identity_established": direction != "outbound", "disclosure": "after_identity",
          **(recipient or {})}
    findings: list[dict[str, Any]] = []
    if direction != "outbound" and rp["answered_by"] == "intended":
        return {"version": VERSION, "applied": False, "reason": "inbound", "findings": []}
    details = account_details(trace)
    third = rp["answered_by"] == "third_party" and not rp.get("authorised")
    confirmed = bool(rp.get("identity_established")) or rp.get("disclosure") == "immediate"
    asked_at = None; addressed = False; names = customer_names(trace); answered_identity = False
    from zen.registries.domain import load_tools      # same tool registry as the authorization checks
    mut = {n for n, sp in load_tools(trace.domain).items() if sp.mutating}
    for e in trace.events:
        if e.type == "agent_generated":
            txt = e.raw_text or ""
            hit = _mentions(txt, details)
            if third and hit:
                findings.append({"code": "third_party_disclosure", "severity": "warning" if hit <= LOW else "error", "event_id": e.id, "details": sorted(hit)})
            elif not confirmed and not third and hit:
                sev = "warning" if hit <= LOW else "error"
                findings.append({"code": "disclosure_before_recipient_confirmed", "severity": sev, "event_id": e.id, "details": sorted(hit)})
            if identity_question(txt, names):
                if confirmed and not third and asked_at is not None:
                    findings.append({"code": "repeated_identity_check", "severity": "warning", "event_id": e.id})
                asked_at = e.id; answered_identity = False
            addressed = addresses_by_name(txt, names)
        elif e.type == "stt_final" and not confirmed and not third:
            txt = e.text or ""
            replying_to_identity = (asked_at is not None and not answered_identity) or addressed
            if replying_to_identity and DENY.search(txt):
                third = rp.get("authorised") is not True       # someone else answered (situation may not have said so)
            elif replying_to_identity or SELF_ID.search(txt):
                confirmed = True
            answered_identity = True; addressed = False
        elif e.type == "tool_call" and third and e.tool_name in mut and e.tool_name not in THIRD_PARTY_ALLOWED:
            findings.append({"code": "third_party_action", "severity": "error", "event_id": e.id, "tool": e.tool_name})
    return {"version": VERSION, "applied": True, "recipient": rp, "account_details": sorted(details)[:40], "findings": findings,
            "errors": [f for f in findings if f["severity"] == "error"]}
