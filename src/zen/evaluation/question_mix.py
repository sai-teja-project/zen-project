"""question-mix/1 (analysis only, owner 2026-11-30): the kind of question an agent turn ENDS with. Not used by any gate or by the
tightener (style-tightener/2 still uses question_kinds.protected).

Kinds, first match wins, in this order:
  safety, check_in   (filler: "anything else?", "okay?", "samjhe?", "சரியா?", closers),
  identity, consent, choice   (question-kinds/1 regexes and its two extra rules, unchanged),
  missing_value      INFORMATION REQUEST (question-mix/2): asks the caller for a value (number, date, time, amount, place) or a
                      fact the agent needs (a wh-question, or a yes/no question about the caller's situation: "क्या आपने service
                      करवाई थी?", "car ஓடுதா?"); also a read-back tag question on a value ("TN38EF2210, सही है?"), which confirms
                      a value and is not filler,
  other.
check_in precedes identity/consent because question-kinds/1 also matches some fillers ("can I help with anything else?" hits the
consent pattern "can I"; "ஓகேவா?" is in its consent list; a short honorific question counts as identity there)."""
from __future__ import annotations

import re

from zen.engine import question_kinds as QK

VERSION = "question-mix/2"   # /2 (REF-2): romanised consent / check-in forms; missing_value = information request
ORDER = ["safety", "check_in", "identity", "consent", "choice", "missing_value", "other"]
FILLER = {"check_in"}

CHECK_IN = re.compile(
    r"anything else|any other (?:question|help|query|doubt)|anything more|something else|help you with|can i help|"
    r"is that (?:ok|okay|clear|fine|alright)|does that (?:help|work)|"
    r"और कुछ|कुछ और|कोई और|और कोई|aur kuch|kuch aur|koi aur|aur koi|और (?:मदद|सहायता)|"
    r"வேற (?:ஏதாவது|எதாவது|ஏதும்|ஏதேனும்)|வேறு (?:ஏதாவது|எதாவது|ஏதும்|ஏதேனும்)|வேற (?:ஹெல்ப்|help)|வேற எதுவும்", re.I)
TAG = re.compile(r"^(?:\S+\s+){0,2}(?:ok|okay|ठीक है|theek hai|thik hai|सही है|sahi hai|समझ(?:े|ा|ी)|samjh\w*|clear|right|हाँ|haan|"
                 r"चलेगा|ஓகேவா|ஓகே|சரியா|சரிதானே|புரிஞ்சுதா|புரியுதா|ஓகேங்களா|சரிங்களா)\s*(?:\S+\s*)?\?$", re.I)
CONSENT_ROM = re.compile(r"\b(?:kar|bhej|book|confirm|schedule|transfer|connect|cancel|register)\s*(?:doon|du|dun|dein|de|dijiye|karun|karu|karoon)\b|"
                         r"\b(?:karun|karu|karoon|bhejun|bheju|bhejoon)\b|\bchalega\b|\bthik rahega\b|\btheek rahega\b|\bpannattuma\b|"
                         r"\banuppattuma\b|\bpannalama\b|\bpodava\b|\banuppava\b|\bok(?:ay)?\s*(?:na|naa|hai na)\b|"
                         r"मैं .{0,30}(?:दूँ|दूं|करूँ|करूं|भेजूँ|भेजूं)|कर (?:दें|दीजिए)\s*\?|बुक कर", re.I)
CHECK_IN_ROM = re.compile(r"\b(?:aur|or) (?:kuch|koi)\b|\bkuch aur\b|\bkoi aur\b|\bvera (?:ethavathu|edhavadhu|enna)\b|\banything\b|"
                          r"\b(?:samajh|samjh)\s*(?:aaya|gaye|gayi|gaya)\b|समझ (?:आया|गए|गई|गया)|\bclear\s*(?:hai|ho gaya)\b|क्लियर", re.I)
INFO = re.compile(
    r"(?<!\S)(?:क्या|क्यों|क्यूँ|कैसे|कैसा|कैसी|कौन|कौनसा|किसने|किसको|किसका|किस|कहाँ|कहां|कब|कितना|कितनी|कितने)(?!\S)|"
    r"\b(?:kya|kyon|kyun|kaise|kaisa|kaisi|kaun|kis|kahan|kahaan|kab|kitna|kitni|kitne|what|why|how|who|which|whom|whose|do you|did you|"
    r"are you|have you|is it|is your|does|will you|were you)\b|"
    r"என்ன|ஏன்|எப்படி|யார்|எங்க|எங்கே|எப்போ|எப்போது|எவ்வளவு|எவ்ளோ|எத்தனை|எது|எந்த|"
    r"\b(?:enna|ennaa|yen|yaen|eppadi|epdi|yaar|yaaru|enga|engae|eppo|eppa|evlo|evalo|evvalavu|ethana|edhana|ethu|edhu|entha|endha)\b|"
    r"\b[a-z]{3,}(?:aa|ah|la|lla|ma|mma|nga|ngala|ngla|kka|kaa|ya|yaa|vaa|daa|thaa|dhaa)\s*\?$|"         # romanised Tamil yes/no suffix
    r"\b(?:can|could|would|should|shall) (?:you|we|i)\b|\b(?:is|are) there\b|\bany\b|"
    r"\S+(?:ா|ஆ|ாங்க|ீங்களா|ீங்கள|ிங்களா|ுமா|ுதா|ிருக்கா|ிட்டீங்களா|ியா|ாதா)\s*\?$|"           # Tamil yes/no suffix -ஆ
    r"(?<!\S)(?:है|हैं|था|थी|थे|हो|होगा|होगी|रहे हैं|रही हैं|रहा है|रही है|सकते हैं|सकती हैं|चाहिए|ना|न)\s*\?$|"    # Hindi yes/no question
    r"\b(?:hai|hain|tha|thi|the|ho|hoga|hogi|chahiye|na|naa)\s*\?$", re.I)
BACKCHANNEL = re.compile(r"^(?:\S+[,\s]+)?(?:अच्छा|achha|acha|accha|अरे|arey|are|सच(?:\s*में)?|sach(?:\s*mein)?|हम्म|hmm+|हां|haan|ओह|oh|really|"
                         r"अप्प?டியா|அப்படியா|அப்டியா|ஓ|ஓஹோ|ஆமா|aama|appadiya)\s*\?$", re.I)
MISSING = re.compile(
    r"\bnumber\b|\bdate\b|\btime\b|\bwhen\b|how much|how many|\bwhere\b|what is your|what's your|\bamount\b|\blocation\b|\bid\b|"
    r"नंबर|नम्बर|तारीख|डेट|समय|टाइम|कब|कितन|कहाँ|कहां|बताइए|बताइये|बताएं|बताएँ|bataiye|bataye|batayein|kab\b|kitn|kahan|"
    r"எப்போ|எப்ப|எவ்வளவு|எவ்ளோ|எத்தனை|எங்க|எந்த நேரம்|சொல்லுங்க|சொல்ல முடியுமா|நம்பர்|தேதி|நேரம்|டைம்|இடம்", re.I)


def readback(q: str) -> bool:
    """a tag question on a value the agent reads back (a digit or a record id in the clause)."""
    return bool(TAG.search(q.strip()) and re.search(r"\d|\b[A-Z]{2,}[-\s]?\d", q))


def ending_clause(text: str) -> str | None:
    t = (text or "").replace("<end_call/>", "").strip()
    if not t.endswith("?"): return None
    qs = QK.question_clauses(t)
    return qs[-1] if qs else t


def kind(text: str) -> str | None:
    """the kind of the question the turn ends with; None when the turn does not end with '?'."""
    q = ending_clause(text)
    if q is None: return None
    from zen.engine.v2_gates import PROMISE, SEND_VERB
    if QK.KINDS["safety"].search(q): return "safety"
    if readback(q): return "missing_value"          # "<value>, सही है?" confirms a value: not filler
    if CHECK_IN.search(q) or CHECK_IN_ROM.search(q) or TAG.search(q.strip()): return "check_in"
    if QK.KINDS["identity"].search(q) or (len(q.split()) <= 6 and QK.HONORIFIC_Q.search(q)): return "identity"
    if QK.KINDS["consent"].search(q) or CONSENT_ROM.search(q) or (PROMISE["send"].search(q) and SEND_VERB.search(q)) or PROMISE["callback"].search(q):
        return "consent"
    if QK.KINDS["choice"].search(q): return "choice"
    if BACKCHANNEL.search(q.strip()): return "other"                # a reaction ("अच्छा?", "அப்படியா?"), not a request
    if MISSING.search(q) or INFO.search(q): return "missing_value"
    return "other"
