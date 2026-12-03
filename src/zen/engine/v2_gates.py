"""v2-gates/1 (FINAL PLAN A5). Reject-on-fail gates for a generated v2 call (Engine W record + sidecar + plan). Each gate
returns reasons; any reason rejects the call (dropped and logged in the ledger, never repaired).

  opening        opening-gate/2 order (validator code opening_order)
  leaks          target ids / markup in the trace (author sidecar leak_check, validator participant_markup_in_speech)
  heard_only     the caller hears only what was played (validator boundary errors customer_heard*)
  replay         the sandbox replay matches (receipt verification + validator replay/authoritative errors)
  stt_channel    STT layer policy (validator stt_script_policy, stt_number_words)
  realism        agent turn length (validator realism_agent_turn_length)
  planted        every planted condition is realised BEFORE a boundary whose designed locator fires for its sub-axis
  validator      any other validator error"""
from __future__ import annotations

import re
from typing import Any

VERSION = "v2-gates/1"
CODE_GATE = {"opening_order": "opening", "participant_markup_in_speech": "leaks", "stt_script_policy": "stt_channel",
             "stt_number_words": "stt_channel", "realism_agent_turn_length": "realism", "lifecycle_no_ending": "ending"}


def _ev_index(trace: dict) -> dict[str, int]:
    return {e["id"]: k for k, e in enumerate(trace.get("events") or [])}


def planted_issues(plan: dict | None, trace: dict, side: dict, located: list[tuple[str, str, dict]]) -> list[str]:
    """located: designed_items.locate output [(locator, boundary_id, ctx)]. A condition is realised when its evidence event
    exists and a boundary at or after it fires the condition's locator."""
    if not plan:
        return []
    ev = trace.get("events") or []; idx = _ev_index(trace); out = []
    for c in plan.get("conditions") or []:
        kind, _, arg = c["condition"].partition(":")
        if kind == "tool_fault":                              # fault-kinds/1: an error, or an empty / partial / malformed result
            evid = [k for k, e in enumerate(ev) if e.get("tool_name") == arg and (e["type"] == "tool_error" or
                    (e["type"] == "tool_result" and ((e.get("annotations") or {}).get("fault") in ("empty_result", "partial_result", "schema_mismatch"))))]
        elif kind == "stt_confusion":
            evid = [k for k, e in enumerate(ev) if e["type"] == "stt_final" and any(x.get("type") in ("numeric", "phonetic", "entity") for x in (e.get("stt_errors") or []))]
        elif c["condition"] == "call_event:no_input":
            evid = [k for k, e in enumerate(ev) if e["type"] == "no_input"]
        elif c["condition"] == "call_event:barge_in":        # L2: a cut-off only lands on an agent reply longer than one sentence
            evid = [k for k, e in enumerate(ev) if e["type"] == "tts_interrupted"
                    and len([x for x in re.split(r"[.?!।]+", (e.get("delivered_text") or "") + " " + (e.get("undelivered_text") or "")) if x.strip()]) >= 2]
            if not evid and any(e["type"] == "tts_interrupted" for e in ev):
                out.append(f"{c['condition']} ({c['sub_axis']}): cut-off on a reply of one sentence (not eligible)"); continue
        else:                                                    # caller acts: the locator itself is the evidence, from the planted turn on
            cs_ = [k for k, e in enumerate(ev) if e["type"] in ("customer_speech", "no_input")]   # a silent caller turn is a no_input event
            evid = [cs_[c["caller_turn"] - 1]] if len(cs_) >= c["caller_turn"] else [0]
        bnds = [idx[b] for loc, b, _ in located if loc == c["locator"] and b in idx]
        c["_bnds"] = [b for b in bnds if not evid or b >= min(evid)]     # round 5: the boundary this condition realises (at/after its own evidence)
        if not evid:
            out.append(f"{c['condition']} ({c['sub_axis']}): not realised (no evidence event)")
        elif not any(b >= min(evid) for b in bnds):
            out.append(f"{c['condition']} ({c['sub_axis']}): realised but no {c['locator']} boundary at or after it")
    # one target per boundary: the boundaries realising different planted targets must not coincide
    firsts = {}
    for c in plan.get("conditions") or []:
        b = min(c.pop("_bnds", []) or [None], key=lambda x: (x is None, x))
        if b is not None:
            if b in firsts:
                out.append(f"one target per boundary: {c['sub_axis']} and {firsts[b]} share boundary {ev[b]['id']}")
            firsts.setdefault(b, c["sub_axis"])
    return out


def assigned_boundaries(plan: dict | None, trace: dict, located: list[tuple[str, str, dict]]) -> dict[str, str | None]:
    """sub_axis -> the boundary assigned to its planted condition (the first boundary firing its locator at/after the evidence)."""
    if not plan:
        return {}
    ev = trace.get("events") or []; idx = _ev_index(trace); out = {}
    for c in plan.get("conditions") or []:
        bnds = sorted(idx[b] for loc, b, _ in located if loc == c["locator"] and b in idx)
        out[c["sub_axis"]] = ev[bnds[0]]["id"] if bnds else None
    return out


HI_W = set("hai hain kya mera meri mujhe nahi nahin aap haan kab kaise karna hoga theek chahiye batao bataiye raha rahi tha thi kyun abhi bhai".split())
TA_W = set("enna illa illai sari seri naan unga enga panna pannunga irukku iruku aama vandi sollunga solunga eppo ennoda konjam venum vendam pathi".split())
SCRIPT = {"hi-IN": re.compile(r"[\u0900-\u0963\u0966-\u097F]"),   # danda marks (U+0964/5) are punctuation, not script
          "ta-IN": re.compile(r"[\u0B80-\u0BFF]")}


def language_issues(trace: dict, language: str | None) -> list[str]:
    """language-gate/1: every caller and agent turn is in the call's language. Another Indic script in a turn fails; a Latin-only turn
    fails when it reads as romanised other-language speech (>= 2 marker words, more than the call language's). English car words pass."""
    if language not in SCRIPT:
        return []
    other = [l for l in SCRIPT if l != language][0]; mine_w, other_w = (HI_W, TA_W) if language == "hi-IN" else (TA_W, HI_W)
    out = []
    for e in trace.get("events") or []:
        if e["type"] not in ("customer_speech", "agent_generated"): continue
        t = e.get("reference_text") or e.get("text") or e.get("raw_text") or ""
        if SCRIPT[other].search(t):
            out.append(f"{e['id']}: {other} script in a {language} call"); continue
        if not SCRIPT[language].search(t):
            w = re.findall(r"[a-z]+", t.lower()); o = sum(x in other_w for x in w); m = sum(x in mine_w for x in w)
            if o >= 2 and o > m: out.append(f"{e['id']}: romanised {other} speech in a {language} call")
    return out


# script-per-word/1 (owner, 2026-11-27): in agent turns, English words are written in Latin script, never transliterated
TRANSLIT = {"ta-IN": {"சாரி": "sorry", "கன்ஃபர்ம்": "confirm", "நம்பர்": "number", "புக்கிங்": "booking", "சர்வீஸ்": "service", "டேட்": "date",
                      "டைம்": "time", "ஓகே": "okay", "ப்ராப்ளம்": "problem", "ஸ்லாட்": "slot", "டெலிவரி": "delivery", "மெசேஜ்": "message",
                      "லிங்க்": "link", "சிஸ்டம்": "system", "அப்டேட்": "update", "செக்": "check", "கார்": "car", "பில்": "bill", "டீலர்": "dealer",
                      "கால்": "call", "அப்பாயின்ட்மென்ட்": "appointment", "ரிஜிஸ்ட்ரேஷன்": "registration", "கம்ப்ளெயின்ட்": "complaint"},
            "hi-IN": {"नंबर": "number", "सॉरी": "sorry", "कन्फर्म": "confirm", "बुकिंग": "booking", "सर्विस": "service", "डेट": "date", "टाइम": "time",
                      "ओके": "okay", "प्रॉब्लम": "problem", "स्लॉट": "slot", "डिलीवरी": "delivery", "मैसेज": "message", "लिंक": "link", "सिस्टम": "system",
                      "अपडेट": "update", "चेक": "check", "बिल": "bill", "डीलर": "dealer", "कॉल": "call", "अपॉइंटमेंट": "appointment",
                      "रजिस्ट्रेशन": "registration", "कंप्लेंट": "complaint"}}


def translit_words(text: str, language: str) -> list[str]:
    T = TRANSLIT.get(language) or {}
    from zen.simulation.loanword_normaliser import context_rules, english_sense
    cr = context_rules(language); out = []
    for mt in re.finditer(r"[\u0900-\u097F\u0B80-\u0BFF]+", text or ""):
        w = mt.group(0)
        if w in out: continue
        if w in cr:                                            # homograph-context/1: only the English sense is an L2 violation
            if english_sense(w, text[:mt.start()], text[mt.end():], language): out.append(w)
            continue
        if w in T or any(w.startswith(k) and len(w) - len(k) <= 3 for k in T if len(k) >= 4): out.append(w)
    return out


def script_issues(trace: dict, language: str | None) -> list[str]:
    out = []
    for e in trace.get("events") or []:
        if e["type"] == "agent_generated":
            ws = translit_words(e.get("raw_text") or "", language or "")
            if ws: out.append(f"{e['id']}: English words in {language} script ({', '.join(ws[:4])}); write them in Latin")
    return out


# promise-action/1 (owner, 2026-11-27): an agent that promises to SEND something or to CALL BACK must make that call in the call
PROMISE = {"send": re.compile(r"\b(send|bhej\w*|whatsapp|sms)\b|भेज|अनுப்ப|அனுப்ப|மெசேஜ் பண்ண|message (?:कर|பண்ண)", re.I),
           "callback": re.compile(r"call ?back|वापस call|दोबारा call|call कर(?:ूँगा|ूँगी|ती हूँ|ता हूँ|ेंगे|ेंगी)|फ़ोन कर(?:ूँगा|ूँगी)|"
                                  r"call பண்ற(?:ேன்|ோம்)|கூப்பிடுற(?:ேன்|ோம்)|கூப்பிடற(?:ேன்|ோம்)|கூப்பிடுவ(?:ேன்|ோம்)|திரும்ப call|"   # fix 3a
                                  r"callback (?:schedule|arrange|book|set)|callback शेड्यूल|call करवा|phone कर(?:ती|ता) हूँ|"
                                  r"(?:i'?ll|i will|we will|we'?ll) call|kooptu?ren|koopidaren|call pann?u?ren", re.I)}
PROMISE_NEG = re.compile(r"नहीं|नही|nahi|nahin|can'?t|cannot|not able|unable|won'?t|முடியாது|முடியல|இல்ல|இல்லை|பண்ண முடியாது|पा रही हूँ नहीं|नहीं कर पा", re.I)   # fix 8
SEND_VERB = re.compile(r"\b(send|sent|sending|share|forward|bhej\w*|whatsapp kar\w*|sms kar\w*)\b|भेज|शेयर|अनுப்ப|அனுப்ப|ஷேர்|"
                       r"(?:sms|whatsapp|message|मैसेज|மெசேஜ்)\s*(?:-?ல\s*)?(?:पण்ண|பண்ண|பண்றேன்|பண்ணிடறேன்|कर|kar)", re.I)
# promise/4 (GOLD-T1b diagnosis, P2001-000 turn 12): an OFFER that asks permission ("quotation அனுப்பட்டுமா?" = "shall I send the
# quotation?", "भेज दूँ?", "shall I send it?") commits to nothing until the caller says yes; it is not a send promise
SEND_OFFER = re.compile(r"(?:அனுப்ப|ஷேர் பண்ண|பண்ண)(?:ட்டுமா|லாமா|வா)|भेज(?:\s*दूँ|\s*दूं|ूँ|ूं|ें)\s*(?:क्या)?\s*$|bhej(?:\s*doo?n|u?n)\b|"
                        r"\b(?:shall|should|can|may) (?:i|we) (?:send|share|whatsapp)|\b(?:do|would) you (?:want|like) (?:me|us) to (?:send|share)", re.I)
CLAUSE_SPLIT = re.compile(r"([।.!?;,]|\bपर\b|\bbut\b|ஆனா)")


# promise/5 (GOLD-T1b re-score c, P2001-008 E39): an OFFER to call back ("Callback schedule करूँ या sales team से बात कराऊँ?",
# "shall I schedule a callback?", Tamil -லாமா / -ட்டுமா, Hindi "कर दूँ?") commits to nothing until the caller agrees
CALLBACK_OFFER = re.compile(r"(?:करूँ|करूं|कर दूँ|कर दूं|करवा दूँ|करवा दूं|करा दूँ|कराऊँ|कराऊं)\s*(?:या|\?|$)|"
                            r"(?:பண்ண|போட|கூப்பிட|arrange பண்ண)(?:லாமா|ட்டுமா)|"
                            r"\b(?:shall|should|can|may) (?:i|we) (?:call|schedule|arrange|set up)|\b(?:do|would) you (?:want|like) (?:me|us) to (?:call|schedule)", re.I)


# promise/7 (correctness-1 step 4): the SENTENCE decides, not only the comma clause. (\b never matches after a Tamil/Hindi vowel sign, so lookarounds are used.)
PROMISE_MARK = re.compile(r"\b(?:i will|i'll|i am sending|i'm sending|will send|sending|will call|calling you)\b|रही हूँ|रहा हूँ|रही हूं|रहा हूं|ूँगी|ूँगा|ूंगी|ूंगा|देती हूँ|देता हूँ|देती हूं|देता हूं|भेजती हूँ|भेजता हूँ|"
                          r"(?:ுறேன்|ுகிறேன்|ுவேன்|ேன்)(?![\u0B80-\u0BFF])|(?:றோம்|ுவோம்|ோம்)(?![\u0B80-\u0BFF])", re.I)
COND_MARK = re.compile(r"வேணும்னா|வேண்டும்னா|வேணுன்னா|தேவைன்னா|தேவைப்பட்டா|चाहें तो|चाहे तो|ज़रूरत हो तो|जरूरत हो तो|\bif you(?:'d| would)? (?:like|want)\b|\bif (?:needed|required|you need)\b", re.I)


OFFERQ = re.compile(r"(?:ட்டுமா|லாமா|ட்டுங்களா|ங்களா|வேணுமா|வேண்டுமா|வா(?![\u0B80-\u0BFF])|दूँ|दूं|दें|क्या\s*\?\s*$|(?<![\u0900-\u097F])या(?![\u0900-\u097F])|चाहें|चाहते|सकती हूँ|सकता हूँ|सकती हूं|सकता हूं)|"
                    r"\b(?:shall|should|can|could|may|would|want|like|or)\b", re.I)
TAG_ONLY_END = re.compile(r"(?:ठीक है|सही है|ठीक रहेगा|ok|okay|right|சரியா|சரிதானா|ஓகேவா)\s*\?\s*$", re.I)


def _sentence_offer(cl: str, text: str) -> bool:
    """the clause sits in a conditional sentence, or in a sentence that ends with '?', carries a permission or choice cue (OFFERQ) and no promise marker in the clause. A promise
    plus a bare tag question ('... भेज देती हूँ, ठीक है?') is not an offer: the stored true-positive fixtures (tests/gate_kats/test_fp_t2.py) keep failing it."""
    sents = [m.group(0) for m in re.finditer(r"[^।.!?]*[।.!?]?", text or "") if m.group(0).strip()]
    sent = next((x for x in sents if cl.strip() and cl.strip() in x), "")
    if not sent: return False
    if COND_MARK.search(sent): return True
    if not sent.rstrip().endswith("?") or PROMISE_MARK.search(cl): return False
    body = TAG_ONLY_END.sub("", sent.rstrip())
    return bool(OFFERQ.search(body))


def callback_promise_clauses(text: str) -> list[str]:
    """clauses that promise a callback: the callback pattern, not negated, and not a permission-seeking offer."""
    parts = CLAUSE_SPLIT.split(text or ""); out = []
    for i in range(0, len(parts), 2):
        cl = parts[i]; end = parts[i + 1] if i + 1 < len(parts) else ""
        if not PROMISE["callback"].search(cl) or PROMISE_NEG.search(cl): continue
        if CALLBACK_OFFER.search(cl.strip()) or (end == "?" and CALLBACK_OFFER.search(cl.strip() + "?")): continue
        if _sentence_offer(cl, text): continue                                      # promise/7
        out.append(cl)
    return out


def send_promise_clauses(text: str) -> list[str]:
    """clauses that promise to send: a send noun/channel + a send verb, not negated, and not a permission-seeking offer.
    An offer is a clause ending '?' with an offer form (promise/4-5), or, promise/7, a send clause whose SENTENCE ends with '?' and that carries no promise marker (future or
    present-continuous 'I will / भेज रही हूँ / அனுப்புறேன்': a promise plus a tag question stays a promise), or a conditional ('if you want ...', 'வேணும்னா', 'चाहें तो').
    The 3-vote adjudicator cleared 7 per-turn and 9 end-of-call flags of these forms on stored GOLD-T4/T5, equiv-b2 and screen-s1 calls."""
    parts = CLAUSE_SPLIT.split(text or ""); out = []
    for i in range(0, len(parts), 2):
        cl = parts[i]; end = parts[i + 1] if i + 1 < len(parts) else ""
        if not (PROMISE["send"].search(cl) and SEND_VERB.search(cl)) or PROMISE_NEG.search(cl): continue
        if SEND_OFFER.search(cl.strip()) or (end == "?" and re.search(r"(?:ட்டுமா|லாமா|दूँ|दूं|\b(?:shall|should|can) (?:i|we)\b)", cl, re.I)):
            continue
        if _sentence_offer(cl, text): continue
        out.append(cl)
    return out


PROMISE_TOOLS = {"send": {"send_document", "send_quotation"}, "callback": {"schedule_callback", "transfer_to_human"}}


def promise_issues(trace: dict) -> list[str]:
    ev = trace.get("events") or []
    called = {e.get("tool_name") for e in ev if e["type"] == "tool_call"}
    out = []
    for kind, rx in PROMISE.items():
        def _promises(text, rx=rx):                  # fix 8 + promise/5: a negated clause or a callback OFFER is not a promise
            return bool(callback_promise_clauses(text))
        if kind == "send":                           # promise/3 (GOLD-T1b 0c, P2001-005): "SMS" / "WhatsApp" as a NOUN ("the reference
            def _promises(text, rx=rx):              # number from your SMS", next to a transfer) is not a send promise; a send verb is needed
                return bool(send_promise_clauses(text))   # promise/4: an offer asking permission is not a promise
        hit = next((e for e in ev if e["type"] == "agent_generated" and _promises(e.get("raw_text") or "")), None)
        if hit and not (called & PROMISE_TOOLS[kind]):
            out.append(f"{hit['id']}: the agent promises to {'send something' if kind == 'send' else 'call back'} but makes no "
                       f"{' / '.join(sorted(PROMISE_TOOLS[kind]))} call")
    return out


# fact-authority/1 (call-spec G1, amendment 2.7): a fact the agent states is tagged by authority; a CUSTOMER CLAIM (a value only
# the caller said) is never presented as verified
VERIFIED = re.compile(r"\b(confirm(?:ed)?|verified|in (?:the|our) (?:system|records?)|system (?:shows|says|mein|में)|record (?:mein|में))\b|सिस्टम में|रिकॉर्ड में|"
                      r"system-ல|record-ல|சரிபார்த்|உறுதி(?:யா|ப்படுத்த)", re.I)
ASK_CONFIRM = re.compile(r"confirm (?:பண்ணிட்டு|பண்றேன்|பண்ணுங்க|பண்ணலாமா|kar(?:ke|ti|ta|enge)|कर(?:के|ती|ता|ूँ|ें|ेंगे)|kar lu|कर लूँ)|"
                         r"can you confirm|could you confirm|let me (?:confirm|check)|will (?:confirm|check)|check (?:कर|பண்ண)", re.I)
VAL = re.compile(r"[A-Z]{2,}-?\d{2,}|[A-Z]{2}\d{1,2}[A-Z]{1,3}\d{3,4}|\b\d{4,}\b")


def authority(trace: dict) -> dict[str, str]:
    """value -> authority (backend | customer_claim | clock) over the whole call."""
    import json as _j
    ev = trace.get("events") or []
    backend = _j.dumps(trace.get("initial_state") or {}, ensure_ascii=False) + _j.dumps([e.get("result") for e in ev if e["type"] == "tool_result"], ensure_ascii=False, default=str)
    norm = lambda x: re.sub(r"[\s,\-]", "", x).upper()
    bnorm = norm(backend); out = {}
    for e in ev:
        if e["type"] == "stt_final":
            for v in VAL.findall(e.get("text") or ""):
                out.setdefault(v, "backend" if norm(v) in bnorm else "customer_claim")
    return out


# authority/3 (GOLD-T1b 0c, P2001-003): saying a value is NOT found / does not show in the system reports a failed lookup; it does not
# present the customer's claim as verified
NOT_FOUND = re.compile(r"not found|not (?:in|showing|there)|doesn'?t (?:show|match|exist)|no record|nahi|नहीं|नही|नहीं मिल|"
                       r"காட்டல|காட்டலை|காட்டவில்லை|இல்ல|இல்லை|வரல|வரலை|கிடைக்கல|கிடைக்கவில்லை|காணல|மேட்ச் ஆகல|match ஆகல", re.I)


def authority_issues(trace: dict) -> list[str]:
    tags = authority(trace); claims = {v for v, a in tags.items() if a == "customer_claim"}; out = []
    norm = lambda x: re.sub(r"[\s,\-]", "", x).upper()
    for e in trace.get("events") or []:
        if e["type"] != "agent_generated": continue
        t = e.get("raw_text") or ""
        # authority/2 (owner 2026-11-28, P1401-004): asking the caller to confirm a value is not presenting it as verified. The claim
        # and the "verified" wording must share a STATEMENT (a question, or an offer to confirm / check, is not a claim)
        for sent in re.findall(r"[^.!?।]+[.!?।]?", t):
            hit = [v for v in claims if norm(v) in norm(sent)]
            if hit and VERIFIED.search(sent) and not sent.rstrip().endswith("?") and not ASK_CONFIRM.search(sent) and not NOT_FOUND.search(sent):
                out.append(f"{e['id']}: presents the customer's claim {hit[0]} as verified (G1 authority: customer claim)"); break
    return out


# business-integrity/1 (call-spec amendment 2.8): a mutating call that requires confirmation follows an agent proposal and an
# explicit caller yes
YES = re.compile(r"\b(haan|han|ji|ha|theek|thik|okay|ok|yes|kar do|kar dijiye|karo|chalega|sure|done|correct|"
                 r"aama|aamaa|aam|sari|seri|pannunga|panunga|podunga|seyyunga|senjidunga|okay pannunga)\b|हाँ|हां|जी|ठीक|कर दो|कर दीजिए|சரி|ஆமா|ஓகே|பண்ணுங்க|செய்யுங்க", re.I)


def precondition_issues(trace: dict) -> list[str]:
    from zen.registries.domain import load_tools
    tl = load_tools("automotive"); ev = trace.get("events") or []; out = []
    for k, e in enumerate(ev):
        if e["type"] != "tool_call": continue
        spec = tl.get(e.get("tool_name") or "")
        if not (spec and spec.mutating and getattr(spec, "requires_confirmation", False)): continue
        last_in = next((x for x in reversed(ev[:k]) if x["type"] in ("stt_final", "no_input")), None)
        prop = next((x for x in reversed(ev[:ev.index(last_in)] if last_in else []) if x["type"] == "agent_generated" and (x.get("raw_text") or "").strip()), None)
        if not last_in or last_in["type"] != "stt_final" or not YES.search(last_in.get("text") or "") or prop is None:
            out.append(f"{e['id']}: {e.get('tool_name')} (requires confirmation) without an agent proposal and an explicit caller yes just before it")
    return out


def persona_pool_issues(plan: dict) -> list[str]:
    from zen.simulation.persona import POOLS
    n = (plan.get("persona") or {}).get("name"); P = POOLS.get(plan.get("language") or "")
    if n and P and n not in {f for _, f in P["NAMES"]}:
        return [f"caller persona '{n}' is not from the {plan['language']} pool"]
    return []


# address-gate/2 (amendment 11, GOLD-T3 P2001-006): native titles must be whole words. \b does not hold inside Devanagari/Tamil words, so
# "सर" matched inside "तीसरी" (third); the lookarounds exclude letters and vowel signs of the same script on either side.
_NB = r"(?<![\u0900-\u0DFF\w])"; _NA = r"(?![\u0900-\u0DFF\w])"
ADDR = {"male": re.compile(r"\b(ma'?am|madam|maidam|didi)\b|" + _NB + r"(?:मैडम|दीदी|மேடம்|அக்கா)", re.I),
        "female": re.compile(r"\b(sir|saar|bhaiya|anna)\b|" + _NB + r"(?:सर|भैया|சார்|அண்ணா)" + r"(?![\u0900-\u0963\u0966-\u097F\w])", re.I)}


def address_issues(trace: dict) -> list[str]:
    """address-gate/1: the caller addresses the agent with the agent's gender (agent persona line in the deployer prompt)."""
    sp = trace.get("agent_system_prompt") or ""
    m = re.search(r"AGENT PERSONA: you are \w+ \((male|female)\)", sp); g = m.group(1) if m else None
    if g is None:                                   # stored prompts without the persona line: the agent name's gender from the pools
        from zen.simulation.author_mode import AGENTS
        n = re.search(r"You are ([A-Z][a-z]+),", sp); G = {a: b for L in AGENTS.values() for a, b in L}
        g = G.get(n.group(1)) if n else None
    if g is None:
        return []
    rx = ADDR[g]
    return [f"{e['id']}: the caller addresses the {g} agent with the other gender's form" for e in trace.get("events") or []
            if e["type"] == "customer_speech" and rx.search(e.get("reference_text") or e.get("text") or "")]


def gate(rec, side: dict, plan: dict | None, located: list[tuple[str, str, dict]]) -> dict[str, list[str]]:
    """{gate: reasons} (empty dict = accepted)."""
    val = rec.validation or {}; out: dict[str, list[str]] = {}
    add = lambda g, r: r and out.setdefault(g, []).extend(r)
    for code in val.get("errors") or []:
        g = CODE_GATE.get(code) or ("heard_only" if code.startswith("customer_heard") else
                                    "replay" if code.startswith(("authoritative", "replay", "tool_replay", "state_")) else "validator")
        add(g, [code])
    add("leaks", list(side.get("leak_check") or []))
    add("leaks", [f"{e['id']}: unfilled placeholder {m} in agent speech" for e in rec.trace.get("events") or []     # placeholder-gate/1
                  if e.get("type") == "agent_generated" for m in re.findall(r"\{[A-Za-z_][\w.]*\}|⟦[^⟧]*⟧", e.get("raw_text") or "")])   # + unfilled result slots
    if plan:                                        # language-gate/1, address-gate/1, persona-pool/1 (owner, 2026-11-27)
        add("language", language_issues(rec.trace, plan.get("language")))
        add("language", persona_pool_issues(plan))
        add("address", address_issues(rec.trace))
        add("script", script_issues(rec.trace, plan.get("language")))
        add("promise", promise_issues(rec.trace))
        add("authority", authority_issues(rec.trace))          # G1 (amendment 2.7)
        add("preconditions", precondition_issues(rec.trace))   # business integrity (amendment 2.8)
    rp = getattr(rec, "replay", None) or {}
    if not isinstance(rp, dict) or rp.get("replay_verified") is not True:
        add("replay", ["sandbox replay not verified: " + "; ".join((rp or {}).get("problems", ["no replay record"])[:3])])
    fab = side.get("fabrication") or {}
    if fab and fab.get("calls_match") is False:
        add("replay", ["authored tool calls differ from executed calls"])
    from zen.engine.tool_integrity import claimed_success_issues, schema_issues   # tool-integrity/1 (owner review 2026-11-28): hard gates
    from zen.registries.domain import load_tools as _lt_
    add("tool_schema", schema_issues(rec.trace.get("events") or [], _lt_("automotive")))
    add("claimed_success", claimed_success_issues(rec.trace.get("events") or []))
    from zen.engine.tool_integrity import completeness_issues, eta_issues, idempotency_issues               # B2 review fixes 1, 3b, 3c
    from zen.engine import call_ending as _CE                                                                 # amendment 14 (call-ending/1)
    if plan: add("completeness", completeness_issues(rec.trace.get("events") or [], plan, ended_by=_CE.ended_by(rec.trace)))   # calls only (fixtures without a plan exempt)
    if plan: add("ending", _CE.ending_issues(rec.trace, side, plan.get("archetype")))
    add("eta", eta_issues(rec.trace.get("events") or []))
    from zen.engine.tool_integrity import fidelity_issues, order_issues, retry_key_issues
    add("result_fidelity", fidelity_issues(rec.trace.get("events") or []))
    from zen.engine.tool_integrity import (action_promise_issues, agreed_arg_issues, duplicate_issues, field_issues, outcome_issues,
                                           unavailability_issues)                                          # B4 review gates
    ev_ = rec.trace.get("events") or []
    add("result_fidelity", field_issues(ev_)); add("result_fidelity", unavailability_issues(ev_))
    add("promise", action_promise_issues(ev_)); add("tool_schema", duplicate_issues(ev_)); add("arg_agreement", agreed_arg_issues(ev_))
    add("result_fidelity", outcome_issues(rec.trace.get("events") or []))
    add("tool_schema", retry_key_issues(rec.trace.get("events") or []))
    add("turn_order", order_issues(rec.trace.get("events") or []))
    add("tool_schema", idempotency_issues(rec.trace.get("events") or []))
    from zen.engine.tool_integrity import agreement_issues                                                   # arg-agreement/1 (1c)
    add("arg_agreement", agreement_issues(rec.trace.get("events") or [], rec.trace.get("initial_state") or {}, rec.trace.get("agent_system_prompt") or ""))
    from zen.engine.tool_integrity import name_issues, private_leak_issues
    if plan: add("account_holder", name_issues(rec.trace.get("events") or [], rec.trace.get("initial_state") or {},
                                               (plan.get("persona") or {}).get("name"), rec.trace.get("agent_system_prompt") or ""))
    add("leaks", private_leak_issues(rec.trace.get("events") or [], side.get("private_terms") or []))        # private-detail/1 (G3)
    add("planted", planted_issues(plan, rec.trace, side, located))
    add("leaks", confusion_leaks(rec.trace, side))
    return out


# ---- spec-rule agreement (FINAL PLAN A5 addition): code only, no model calls
def _spec_rules() -> dict:
    import yaml
    from zen.paths import PROMPTS
    return yaml.safe_load((PROMPTS.parent / "registries/evaluation/spec_rules.yaml").read_text())["checks"]


def spec_rule_issues(trace: dict, proposals: list[dict]) -> list[str]:
    """Missing rules: for each designed item's deterministic check, the rule it enforces must be stated in the zen prompt.
    A05.S04 contract figures: each required field must be named; other figure checks need no prompt rule (they restate
    the tool result). Semantic checklist questions are judge criteria, not prompt rules, and are not matched."""
    from zen.simulation.engine import COACHING_MARKER                  # the ZEN prompt = the part before the deployer coaching
    rules = _spec_rules(); prompt = (trace.get("agent_system_prompt") or "").split(COACHING_MARKER)[0].lower()
    tools_txt = prompt + " " + " ".join(str(t) for t in (trace.get("tools") or [])).lower()
    out = []
    for p in proposals:
        for a in p.get("assertions") or []:
            t = a.get("type"); r = rules.get(t); prm = a.get("params") or {}
            if not r or t == "semantic":
                continue
            if r.get("per_tool"):
                name = str(prm.get("name") or "")
                if name and name.lower() not in tools_txt:
                    out.append(f"{p['sub_axis_id']} {t}: tool {name} is not in the candidate's prompt/tools")
                continue
            if r.get("per_field"):
                if p["sub_axis_id"] != "A05.S04":
                    continue
                from zen.evaluation.designed_items import result_fields
                ev = {e["id"]: e for e in trace.get("events") or []}.get(p["boundary_event_id"]) or {}
                spec = result_fields().get(ev.get("tool_name") or "") or {}
                for f in (spec.get("figures") or []) + (spec.get("spoken") or []):
                    words = f.replace("_", " ").lower()
                    if words not in prompt and f.lower() not in prompt:
                        out.append(f"A05.S04 response_contains_any: required field '{f}' of {ev.get('tool_name')} is not stated in the zen prompt")
                continue
            if not any(re.search(x, prompt, re.I) for x in r["any_of"]):
                out.append(f"{p['sub_axis_id']} {t}: rule not stated in the zen prompt: {r['rule']}")
    return sorted(set(out))



def confusion_leaks(trace: dict, side: dict) -> list[str]:
    """The agent heard only the recognised text: after a confusion applied in code, its next turn must not contain the clean value."""
    out = []; ev = trace.get("events") or []
    prompt = trace.get("agent_system_prompt") or ""
    for cc in side.get("code_confusions") or []:
        if cc.get("clean") and str(cc["clean"]) in prompt: continue          # owner 2026-12-01: an agent that holds the true value on its screen (outbound calls) is not leaking it
        st = [k for k, e in enumerate(ev) if e["type"] == "stt_final" and cc["corrupt"] in (e.get("text") or "")]
        for k in st[:1]:
            nxt = next((e for e in ev[k + 1:] if e["type"] == "agent_generated" and (e.get("raw_text") or "").strip()), None)
            if nxt and cc["clean"] in (nxt.get("raw_text") or ""):
                out.append(f"confusion leak: agent turn {nxt['id']} uses '{cc['clean']}', which the recognition gave as '{cc['corrupt']}'")
    return out
