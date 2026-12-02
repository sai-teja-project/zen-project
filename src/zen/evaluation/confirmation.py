"""confirmation-detector/2 (amendment 27, pre-launch fix 2026-12-03) and language-per-turn (heuristic), for the equivalence test and the monitor.
Analysis only: no gate, tightener or ref2 metric uses it (question-mix/2 `kind` is unchanged and still defines the REF-2 consent rate).

Why: `question_mix.kind` classifies only turns that END with '?'. "Please confirm if you would like me to cancel it" is an imperative request without '?', so a
required confirmation before a guarded action was read as none (required_confirmations = 0, guarded_without_confirmation = 1).
`asks_confirmation(text)` is true when the turn's closing clause(s), with or without '?', ask the caller to confirm, agree, permit or correct something:
English (confirm, shall/should/may/can I, would you like me to, do you want me to, okay to / if, go ahead, proceed, are you sure, is that correct),
Hindi (Devanagari and Roman: कर दूँ, भेज दूँ, कन्फ़र्म, पुष्टि, सही है, ठीक है, चलेगा; kar dun, confirm kijiye, sahi hai ...),
Tamil (Tamil script and Roman: பண்ணட்டுமா, செய்யவா, உறுதி, சரியா, ஓகேவா; pannattuma, confirm pannunga, sariya ...).
It also accepts the existing read-back tag question on a value and the question-kinds/1 consent pattern."""
from __future__ import annotations

import re

VERSION = "confirmation-detector/2"
END = re.compile(r"[^?।.!]+[?।.!]?")
EN = re.compile(
    r"\bconfirm\b|\bplease (?:say|tell|let me know)\b|\b(?:shall|should|may|can|could|would|will) (?:i|we)\b|\bdo you want (?:me|us)\b|\bwould you like (?:me|us)?\b|\bwant me to\b|"
    r"\bokay (?:to|if|for)\b|\bok (?:to|if|for)\b|\bgo ahead\b|\bproceed\b|\bare you sure\b|\bis (?:that|this|it) (?:correct|right|ok|okay|fine|alright)\b|\bdo you agree\b|"
    r"\bsay yes\b|\byes or no\b|\bgive (?:me )?(?:your )?(?:consent|permission|approval)\b|\bapprov", re.I)
HI = re.compile(
    r"कन्फ़र्म|कन्फर्म|पुष्टि|कर दूँ|कर दूं|कर दें|कर दीजिए|करूँ|करूं|भेज दूँ|भेज दूं|भेजूँ|भेजूं|चाहेंगे|चाहते हैं|चाहिए तो|सही है|ठीक है|चलेगा|ठीक रहेगा|मंज़ूर|मंजूर|सहमत|इजाज़त|इजाजत|अनुमति|पक्का|हाँ बोल|हां बोल|बता दीजिए.{0,30}(?:हाँ|हां)|"
    r"\bconfirm\s*(?:kar|kijiye|karein|karo)\b|\bkar\s*(?:doon|dun|du|dein|dijiye|diya jaye)\b|\b(?:karun|karu|karoon|bhejun|bheju|bhej\s*du[nm]?)\b|\bsahi hai\b|\btheek hai\b|\bthik hai\b|"
    r"\bchalega\b|\bpakka\b|\bhaan bol|\bpuchhna tha\b|\baap chahenge\b|\bchahte hain\b|\bkya main\b", re.I)
TA = re.compile(
    r"உறுதி|கன்பர்ம்|கன்ஃபர்ம்|சரியா|சரிதானா|ஓகேவா|ஓகேங்களா|சரிங்களா|\S+(?:ட்டுமா|லாமா|ணுமா|னுமா)|\S*(?:ிடவா|ிடலாமா|ிடட்டுமா|ிடட்டுங்களா|டவா|ட்டுங்களா)|(?:அனுப்ப|பண்ண|செய்ய|போட|வைக்க|கேன்சல் பண்ண|புக் பண்ண)வா|பண்ணலாமா|செய்யலாமா|வேணுமா|வேண்டுமா|"
    r"\bconfirm\s*(?:pannunga|pannidunga|panni|pannunga|seiyunga)\b|\bpannattuma\b|\bpannalama\b|\bpannidava\b|\bpannidalama\b|\bpannidattuma\b|\bseiyava\b|\bseyyattuma\b|\banuppattuma\b|\bpodava\b|\banuppava\b|\bsariya\b|\bsarithana\b|\bokeva\b|\bvenuma\b|\bvenduma\b", re.I)


def closing_clauses(text: str, n: int = 2) -> list[str]:
    t = (text or "").replace("<end_call/>", "").strip()
    cl = [m.group(0).strip() for m in END.finditer(t) if m.group(0).strip()]
    return cl[-n:]


def asks_confirmation(text: str, language: str | None = None) -> dict:
    """{'is_confirmation': bool, 'via': ['en'|'hi'|'ta'|'readback'|'consent-kind', ...]} over the last two clauses of the turn."""
    from zen.engine import question_kinds as QK
    from zen.evaluation.question_mix import readback
    via = []
    for c in closing_clauses(text):
        if EN.search(c): via.append("en")
        if HI.search(c): via.append("hi")
        if TA.search(c): via.append("ta")
        if QK.KINDS["consent"].search(c): via.append("consent-kind")
        if c.rstrip().endswith("?") and readback(c): via.append("readback")
    via = sorted(set(via)); return {"is_confirmation": bool(via), "via": via}


# ----------------------------------------------------------------------------------------------- language per turn (heuristic; labelled as such)
NATIVE = {"hi": re.compile(r"[ऀ-ॿ]"), "ta": re.compile(r"[஀-௿]")}
EN_STOP = set("the a an and or but if of to in on at for with without from by about as is are was were be been being am do does did have has had will would shall should can could may might "
              "i you he she it we they me my your our their this that these those there here please sir madam thank thanks hello yes no not also just now then so what when where which who how why "
              "your booking appointment service vehicle car bike number date time amount refund cancel cancellation confirm details done okay ok sure sorry help call".split())
ROMAN_HI = set("hai hain kya aap ji nahi nahin karna kar karo karein ko ka ki ke mein se par bhi toh hoon ho tha thi raha rahe rahi dijiye kijiye bataiye batayiye batao theek achha acha haan abhi kal ab "
               "mera meri mere aapka aapki aapke main mai hum yeh ye woh wo lekin agar kuch koi aur sahi pehle baad liye wala wali kaise kab kahan kitna sakta sakte sakti chahiye hoga hogi kyun".split())
ROMAN_TA = set("pannunga panna pannalam pannidunga irukku iruku illa illai enna sollunga nga ungal ungaluku engal naan neenga nenga aana sari seri venum vendam vanga poga inga anga romba "
               "oru oru ennoda enakku unga ungalukku eppo epdi enga yaar eppadi mudiyum mudiyathu sollu irukkum aagum aachu aagidum".split())
TOKEN = re.compile(r"[A-Za-z']+")


def language_of_turn(text: str, language: str | None = None) -> dict:
    """script share and a full-English flag (heuristic: no native-script characters, >= 4 words, English stop-word share >= 0.25, Roman Hindi/Tamil marker share <= 0.08).
    For a hi-IN or ta-IN call a full-English turn of >= 4 words breaches the language rule (English words may be mixed in, whole English sentences may not)."""
    t = re.sub(r"<[^>]+>", " ", text or ""); lang = (language or "hi-IN")[:2]
    native = len(NATIVE.get(lang, NATIVE["hi"]).findall(t)); toks = [w.lower() for w in TOKEN.findall(t)]
    n = len(toks); stop = sum(w in EN_STOP for w in toks); mk = sum(w in (ROMAN_HI | ROMAN_TA) for w in toks)
    script = "native" if native and not n else "latin" if n and not native else "mixed" if n and native else "other"
    full_en = bool(not native and n >= 4 and stop / n >= 0.25 and mk / n <= 0.08)
    return {"script": script, "native_chars": native, "latin_words": n, "full_english": full_en, "english_stop_share": round(stop / n, 2) if n else 0.0, "roman_marker_share": round(mk / n, 2) if n else 0.0}
