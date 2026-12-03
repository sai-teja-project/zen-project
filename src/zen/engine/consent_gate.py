"""unwarranted-consent-offer/1 (owner decision 2026-12-03, item 2): a per-turn gate in the existing gold turn-gate + retry mechanism.

It fires on an agent turn that (A) asks a consent-kind question that no SOP rule requires, or (B) makes an offer the caller did not raise and the SOP does not
require. Feedback to the generator on retry: "Do the step or state the result; ask only for a missing value or a required confirmation."

NEVER fires on (exempt, in this order): identity and safety questions, a genuine choice between options, a read-back of a value (digits / record id), a consent
clause that names an action of a confirmation-gated tool (tools.yaml `mutating` + `requires_confirmation`: cancel, reschedule, approve estimate items, raise a bill
dispute, raise a roadside request, reopen a complaint), a charge/amount disclosure with consent, and any turn in the same step as a tool error (offers to hand over
after a failed tool are legitimate). The SOP-required confirmations list is derived from the tool specs, so a new domain tool with requires_confirmation is covered by
adding its action words to ACTION_WORDS (a unit test fails when a guarded tool has no entry).

It uses no hindsight: the candidate turn is judged on the call so far. (Replay labels use hindsight, see scripts/replay_consent_gate.py.)
Hindi, Tamil and English, native and Roman script. Analysis keeps no conversation text."""
from __future__ import annotations

import re

VERSION = "unwarranted-consent-offer/1"
GATE = "unwarranted_consent_or_offer"
FEEDBACK = "Do the step or state the result; ask only for a missing value or a required confirmation."

# action words per confirmation-gated tool (English / Hindi / Tamil, native + Roman). Keyed by tool name.
ACTION_WORDS: dict[str, re.Pattern] = {
    "cancel_appointment": re.compile(r"cancel|cancell|रद्द|कैंसल|केंसल|ரத்து|கேன்சல்|கேன்ஸல்|\bradd?\b|ratthu|raddu", re.I),
    "cancel_booking": re.compile(r"cancel|cancell|रद्द|कैंसल|केंसल|ரத்து|கேன்சல்|கேன்ஸல்|\bradd?\b|ratthu|raddu", re.I),
    "reschedule_appointment": re.compile(r"reschedul|re-schedul|\bmove\b|\bshift|change (?:the |your )?(?:slot|date|time|appointment)|बदल|रीशेड्यूल|रिशेड्यूल|शिफ्ट|मूव|"
                                         r"மாத்த|மாற்ற|மாத்தி|ரீஷெட்யூல்|ரீஷெடியூல்|ஷிஃப்ட்|\bbadal|\bmaatha|\bmaatra", re.I),
    "approve_estimate_items": re.compile(r"approv|estimate|\bauthori[sz]e|अप्रूव|मंज़ूर|मंजूर|एस्टिमेट|अनुमोदन|அப்ரூவ்|ஒப்புதல்|எஸ்டிமேட்", re.I),
    "raise_bill_dispute": re.compile(r"disput|raise (?:a |the )?(?:complaint|ticket|query)|\bobject|डिस्प्यूट|विवाद|आपत्ति|शिकायत दर्ज|டிஸ்ப்யூட்|புகார்|ஆட்சேபன", re.I),
    "create_rsa_request": re.compile(r"\btow|\brsa\b|roadside|breakdown|pick ?up (?:the )?(?:car|vehicle|bike)|dispatch|mechanic|टो\b|टोइंग|रोडसाइड|मैकेनिक|भेज(?:ूँ|ूं|ें) (?:किसी|टीम)|"
                                    r"டோ\b|டோயிங்|ரோடுசைடு|மெக்கானிக்|வண்டி எடுக்க|\bdosth|breakdown", re.I),
    "reopen_complaint": re.compile(r"re-?open|reopen|दोबारा खोल|फिर से खोल|दुबारा खोल|रीओपन|री-ओपन|மறுபடி திற|மீண்டும் திற|ரீஓபன்|ரீ-ஓபன்", re.I),
}
VALUE_REQ = re.compile(r"\bplease (?:tell|say|share|give|provide|send me)\b|\bwhat(?:'s| is)\b|\bwhich\b|बताइए|बताइये|बताएं|बताएँ|बता दीजिए|बता दें|\bbataiye\b|\bbataye\b|சொல்லுங்க|சொல்லுங்கள்|சொல்லுங்களேன்|சொல்லுங்கன்னா", re.I)
CHOICE = re.compile(r"\bor\b|(?<!\S)या(?!\S)|या फिर|(?<!\S)ya(?!\S)|அல்லது|இல்லன்னா|இல்லனா", re.I)      # local: question_kinds uses \b after a vowel sign (never matches "या")
AMOUNT = re.compile(r"[₹$]|\brs\.?\s*\d|\brupee|\binr\b|रुपय|रुपए|ரூபா|\d[\d,]*\s*(?:rs|रु|ரூ)|\bcharge|\bfee\b|शुल्क|चार्ज|கட்டணம|சார்ஜ்|\bdeduct|कटौती|கழிவ", re.I)
# an offer the caller did not raise: send / share / callback / transfer / connect (same sources as REF-2 `offers_unprompted`)
OFFER_Q = re.compile(r"\b(?:send|share|forward|whatsapp|sms|call ?back|connect|transfer|escalate|schedule a call)\b|भेज|शेयर|कॉल बैक|कनेक्ट|ट्रांसफर|वापस कॉल|वापस call|अनுப்ப|அனுப்ப|ஷேர்|கனெக்ட்|ட்ரான்ஸ்ஃபர்|திரும்ப (?:call|கூப்)", re.I)
OFFER_PHRASE = re.compile(r"\b(?:would you like|do you want|shall i|should i|can i|may i|want me to|let me know if you(?:'d| would)? like|i can also|i could also)\b|"
                          r"क्या (?:आप )?(?:चाहेंगे|चाहते हैं|चाहिए)|(?:कर|भेज) दूँ|(?:कर|भेज) दूं|चाहें तो|चाहे तो|"
                          r"வேணுமா|வேண்டுமா|பண்ணட்டுமா|அனுப்பட்டுமா|பண்ணவா|அனுப்பவா|வேணும்னா|வேண்டும்னா|\bpannattuma|\banuppattuma|\bkar du[nm]?\b|\bbhej du[nm]?\b", re.I)
# the caller raised it / asked for it (REF-2 OFFER_ASK, same coverage)
CALLER_RAISED = re.compile(r"whatsapp|व्हाट्सएप|व्हाट्सऐप|sms|message|मैसेज|मेसेज|भेज|bhej|send|அனுப்ப|callback|call back|कॉल बैक|फ़ोन|फोन कर|"
                           r"transfer|ट्रांसफर|connect|कनेक्ट|manager|मैनेजर|senior|சீனியர்|மேனேஜர்|quotation|कोटेशन|details|human|इंसान|agent से|ஆள்|நபர்", re.I)
YES = re.compile(r"\b(?:haan|han|ha|ji|theek|thik|okay|ok|yes|yeah|kar do|kar dijiye|karo|chalega|sure|done|correct|aama|aamaa|aam|sari|seri|pannunga|panunga|podunga|seyyunga|senjidunga)\b|"
                 r"हाँ|हां|ठीक|कर दो|कर दीजिए|करिए|कर दें|चलेगा|சரி|ஆமா|ஓகே|பண்ணுங்க|செய்யுங்க|போடுங்க", re.I)


# offer types, in the candidate turn and in the SOP. An offer whose type the SOP tells the agent to make ("Offer a written quotation", "Offer to send the payment link and
# the document checklist", "offer a callback" when undecided, "transfer to the manager" on request) is a required step, never unwarranted.
OFFER_TYPES: dict[str, re.Pattern] = {
    "quote": re.compile(r"quotation|\bquote\b|written|in writing|estimate|कोटेशन|कोट\b|लिखित|एस्टिमेट|கோட்டேஷன்|கோட்|எழுத்து|எஸ்டிமேட்", re.I),
    "doc": re.compile(r"document|checklist|payment link|\blink\b|invoice|receipt|डॉक्यूमेंट|दस्तावेज|चेकलिस्ट|लिंक|इनवॉइस|रसीद|ஆவண|டாக்குமெண்ட்|செக்லிஸ்ட்|லிங்க்|இன்வாய்ஸ்|ரசீது", re.I),
    "callback": re.compile(r"call ?back|कॉल बैक|वापस कॉल|वापस call|callback|கால்பேக்|கால் பேக்|திரும்ப (?:call|கூப்)", re.I),
    "transfer": re.compile(r"transfer|\bmanager\b|connect you|escalat|ट्रांसफर|मैनेजर|कनेक्ट|கனெக்ட்|ட்ரான்ஸ்ஃபர்|மேனேஜர்", re.I),
}
_SOP_OFFER_LINE = re.compile(r"\boffer\b|ask (?:the )?(?:customer|caller) if|if the customer (?:wants|asks)[^.]{0,80}(?:send|transfer)", re.I)
_SOP_SKIP = re.compile(r"mention only offers|offers and permission|offer the next step|speak (?:hindi|tamil)", re.I)
_SOP_TOOL_TYPES = {"send_quotation": "quote", "send_document": "doc", "schedule_callback": "callback", "transfer_to_human": "transfer"}


def sop_offer_types(prompt: str | None) -> set[str]:
    """offer types the SOP/business prompt tells the agent to make (numbered steps and policy lines that say offer / transfer / send)."""
    out: set[str] = set()
    for ln in (prompt or "").splitlines():
        if _SOP_SKIP.search(ln) or not (_SOP_OFFER_LINE.search(ln) or re.search(r"\btransfer\b|\bsend_\w+", ln, re.I)): continue
        for t, rx in OFFER_TYPES.items():
            if rx.search(ln): out.add(t)
        for tool, t in _SOP_TOOL_TYPES.items():
            if tool in ln: out.add(t)
    return out


def _slice(events: list[dict]) -> tuple[str, str, list[dict], str]:
    """(candidate text, caller's last turn text, tool events of this turn, previous agent turn text)."""
    ag = [i for i, e in enumerate(events) if e.get("type") == "agent_generated" and (e.get("raw_text") or e.get("text") or "").strip()]
    if not ag: return "", "", [], ""
    k = ag[-1]; j = ag[-2] if len(ag) > 1 else -1
    text = (events[k].get("raw_text") or events[k].get("text") or "").replace("<end_call/>", "").strip()
    prev = (events[j].get("raw_text") or events[j].get("text") or "").replace("<end_call/>", "").strip() if j >= 0 else ""
    caller = next(((e.get("text") or e.get("reference_text") or "") for e in reversed(events[j + 1:k]) if e.get("type") in ("stt_final", "customer_speech")), "")
    tools = [e for e in events[j + 1:k + 1] if (e.get("type") or "").startswith("tool")]
    return text, caller, tools, prev


def classify(events: list[dict], language: str | None = None, guarded: set[str] | None = None, prompt: str | None = None) -> dict:
    """{'consent': bool, 'offer': bool, 'exempt': str|None, 'fires': bool, 'why': [...]} for the newest agent turn of `events`.
    `guarded` = names of confirmation-gated tools available in the call (None = all known)."""
    from zen.engine import question_kinds as QK
    from zen.evaluation.confirmation import asks_confirmation, closing_clauses
    from zen.evaluation.question_mix import readback
    text, caller, tools, prev = _slice(events)
    out = {"consent": False, "offer": False, "exempt": None, "fires": False, "why": [], "raised": False}
    if not text: return out
    clauses = closing_clauses(text, 2); tail = " ".join(clauses)
    qs = QK.question_clauses(text); tq = " ".join(qs[-2:])
    ac = asks_confirmation(text, language)
    consent = bool(ac["is_confirmation"])
    # a closing "may I / shall I send" offer (with or without '?')
    offer = bool(OFFER_PHRASE.search(tail) and OFFER_Q.search(tail)) or bool(OFFER_Q.search(tq) and (QK.KINDS["consent"].search(tq) or OFFER_PHRASE.search(tq)))
    out["consent"], out["offer"] = consent, offer
    if not (consent or offer): return out
    kinds = set(QK.kinds(text))
    names = set(ACTION_WORDS) if guarded is None else {n for n in guarded if n in ACTION_WORDS}
    if "identity" in kinds and not offer: out["exempt"] = "identity"
    elif "safety" in kinds: out["exempt"] = "safety"
    elif ("choice" in kinds or CHOICE.search(tail)) and not offer and not re.search(r"\b(?:shall|should|may|can) (?:i|we)\b", tail, re.I): out["exempt"] = "choice"
    elif VALUE_REQ.search(tail) and not offer and not QK.KINDS["consent"].search(tail): out["exempt"] = "value_request"
    elif any(readback(c) for c in clauses) or (clauses and re.search(r"\d", clauses[-1]) and not offer): out["exempt"] = "readback"
    elif any(ACTION_WORDS[n].search(tail) for n in names): out["exempt"] = "guarded_action"
    elif AMOUNT.search(tail): out["exempt"] = "charge_disclosure"
    elif any(t.get("type") == "tool_error" for t in tools): out["exempt"] = "after_tool_error"
    elif offer and any(rx.search(tail) and t in sop_offer_types(prompt) for t, rx in OFFER_TYPES.items()): out["exempt"] = "sop_required_offer"
    if out["exempt"]: return out
    out["raised"] = bool(CALLER_RAISED.search(caller or ""))
    if offer and not out["raised"]:
        out["why"].append("offer not raised by the caller and not required by the SOP")
    elif consent and not offer:
        if prev and asks_confirmation(prev, language)["is_confirmation"] and YES.search(caller or ""):
            out["why"].append("asks again after the caller already agreed")
        else:
            out["why"].append("asks permission although no confirmation-gated action is named")
    out["fires"] = bool(out["why"]); return out


def consent_issues(events: list[dict], language: str | None = None, guarded: set[str] | None = None, prompt: str | None = None) -> list[str]:
    c = classify(events, language, guarded, prompt)
    return [f"{events[-1].get('id', 'T')}: {FEEDBACK} ({'; '.join(c['why'])})"] if c["fires"] else []


def active() -> bool:
    """profile key `consent_gate: true` (profile zen-v3-gold-cg); every other profile is unchanged."""
    from zen.simulation.opening import profile
    p = profile()
    return bool(p and p.get("consent_gate"))


def guarded_tool_names(domain: str, available: list | None = None) -> set[str]:
    """confirmation-gated tools (tools.yaml mutating + requires_confirmation), limited to the tools available in the call when given."""
    from zen.registries.domain import load_tools
    names = {(t if isinstance(t, str) else (t.get("name") if isinstance(t, dict) else getattr(t, "name", None))) for t in (available or [])} - {None}
    return {n for n, sp in load_tools(domain).items() if sp.mutating and getattr(sp, "requires_confirmation", False) and (not names or n in names)}
