"""question-kinds/1 (owner 2026-11-30, amendment 6): which protected question kinds a turn asks. A turn that asks an identity,
safety, consent or choice question is never rewritten by the tightener (style-tightener/2). Only question clauses (ending in '?')
are classified. hi / ta / romanised / English forms."""
from __future__ import annotations

import re

VERSION = "question-kinds/1"
KINDS: dict[str, re.Pattern] = {
    "identity": re.compile(
        r"\bname\b|speaking (?:with|to)|am i speaking|is this (?:mr|ms|mrs|sir|madam)|\bconfirm (?:your|the) (?:name|number|identity|mobile)|"
        r"\bverif|registered (?:mobile|number|phone)|last (?:four|4) digits|date of birth|\bowner\b|"
        r"नाम|बात कर रह[ाी]|बात.{0,40}से हो रह|बात.{0,15}हो रह|से बात हो|बोल रहे|आप ही|पुष्टि|कन्फ़र्म|कन्फर्म|वेरिफ़|वेरिफाई|रजिस्टर्ड|आखिरी चार|"
        r"\bnaam\b|baat kar rah|bol rahe|aap hi\b|"
        r"(?:சார்|மேடம்|ஸார்|மேடம்|அம்மா|அண்ணா)\S*\s*\S*ங்களா|பெயர்|பேர்|பேசுறீங்க|பேசுறது|பேசறீங்க|நீங்க தான|நீங்கதான|தானே|தானா|உறுதி|கன்ஃபர்ம்|கன்பர்ம்|ரிஜிஸ்டர்|கடைசி நாலு", re.I),
    "safety": re.compile(
        r"\bsafe|\bsafety|highway|accident|injur|\bhurt|smoke|\bfire\b|traffic|roadside|side of the road|"
        r"सुरक्षित|सेफ़|सेफ|हाईवे|सड़क किनारे|दुर्घटना|एक्सीडेंट|चोट|धुआ|आग|ट्रैफ़िक|ट्रैफिक|"
        r"பாதுகாப்பா|பாதுகாப்பான|சேஃப்|சேப்|ஹைவே|ரோட்டு ஓரம|விபத்து|காயம்|புகை|டிராஃபிக்|டிராபிக்", re.I),
    "consent": re.compile(
        r"\b(?:may|can|shall|should) (?:i|we)\b|\bdo you want (?:me|us)|would you like (?:me|us)|\bokay (?:to|if)\b|permission|\bagree|"
        r"\bapprov|go ahead|proceed|"
        r"करूँ|करूं|कर दूँ|कर दूं|भेज दूँ|भेज दूं|भेजूँ|भेजूं|चलेगा|ठीक रहेगा|मंज़ूर|मंजूर|अप्रूव|सहमत|इजाज़त|इजाजत|अनुमति|आगे बढ़|कर दें|"
        r"\S+(?:ட்டுமா|லாமா|ணுமா)|(?:அனுப்ப|பண்ண|செய்ய|போட|வைக்க|அனுப்பி வைக்க)வா\b|பண்ணட்டுமா|அனுப்பட்டுமா|செய்யட்டுமா|போடட்டுமா|ஓகேவா|சம்மதமா|அப்ரூவ்|ஒப்புத|பண்ணலாமா|போகலாமா|ஆரம்பிக்கலாமா", re.I),
    "choice": re.compile(
        r"\bor\b|\bwhich\b|\boption|या फिर|\bया\b|कौन सा|कौनसा|कौन-सा|\bकिस\b|ऑप्शन|\bya\b|\byaa\b|"
        r"எந்த|அல்லது|இல்லன்னா|இல்லனா|ஆப்ஷன்", re.I),
}
SENT_END = re.compile(r"[^?।.!]*\?")


def question_clauses(text: str) -> list[str]:
    return [m.group(0).strip() for m in SENT_END.finditer(text or "")]


HONORIFIC_Q = re.compile(r"(?:\bsir\b|\bmadam\b|\bji\b|जी|साहब|सर|मैडम|சார்|மேடம்)", re.I)


def kinds(text: str) -> list[str]:
    """protected kinds among the question clauses. Also: a short question (<= 6 words) built on an honorific is an identity check
    ("<name> ji?", "<name> சார்ங்களா?"); a question that offers to act (send / call back) asks consent."""
    from zen.engine.v2_gates import PROMISE, SEND_VERB
    qs = question_clauses(text); out = {k for k, rx in KINDS.items() for q in qs if rx.search(q)}
    for q in qs:
        if len(q.split()) <= 6 and HONORIFIC_Q.search(q): out.add("identity")
        if (PROMISE["send"].search(q) and SEND_VERB.search(q)) or PROMISE["callback"].search(q): out.add("consent")
    return sorted(out)


def protected(text: str) -> bool:
    return bool(kinds(text))
