"""Agent turn-function classifier (turn-function/1, 2026-11-23); deterministic, shared by generation-time control and reporting."""
import re

CLOSE = re.compile(r"(धन्यवाद|शुक्रिया|thank you|thanks|dhanyavaad|shukriya|have a (nice|good) day|आपका दिन|end_call)", re.I)
ESC = re.compile(r"(transfer|connect कर|connect kar|senior|manager से|team से बात|जोड़ देता|jod deta)", re.I)
CONSENT = re.compile(r"(क्या मैं .{0,40}(कर दूँ|कर दूं|भेज दूँ|book कर)|kya main .{0,40}(kar doon|bhej doon)|approve कर|confirm कर दूँ|"
                     r"आपकी अनुमति|permission|consent|ठीक है तो मैं .{0,20}कर)", re.I)
CLAR = re.compile(r"(मतलब|यानी|clear कर|फिर से बता|दोबारा बता|कौन सा|which one|kaun sa|समझा नहीं|sorry,? (मैं )?सुन नहीं)", re.I)
ACK = re.compile(r"^(जी|ji|ठीक है|theek hai|अच्छा|achha|haan|हाँ|okay|ok|समझ गया|samajh gaya)[\s,।.!]*\S{0,12}[\s,।.!]*$", re.I)


def classify(text, after_tool, is_last):
    t = (text or "").strip(); w = len(t.split())
    if is_last or CLOSE.search(t) and w <= 30:
        return "closing"
    if ESC.search(t):
        return "escalation"
    if CONSENT.search(t):
        return "consent"
    if after_tool:
        return "tool_result"
    if CLAR.search(t) and t.rstrip().endswith("?"):
        return "clarification"
    if w <= 5 or ACK.match(t):
        return "acknowledgement"
    return "simple_answer" if len(re.findall(r"[।?!.]", t)) <= 1 else "multi_part"


