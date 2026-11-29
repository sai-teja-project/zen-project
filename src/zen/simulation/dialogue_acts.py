"""Empirically grounded turn structure for the customer simulator (dialogue-act-model/1, 2026-11-20).

Diagnosis (same annotator on production vs simulated calls): simulated customers stack ~1.1 extra acts per turn (production
0.19) and disclose unsolicited information 26-37% of turns (production 10%). The excess is act STACKING, not one long act.

Mechanism (no extra model call): the agent's last turn is classified deterministically; a turn plan is SAMPLED from the
production conditional distributions (agent-balanced): number of acts, whether unsolicited disclosure is allowed, and an
information budget for the act type. The customer model chooses WHAT to say from its own private state (agency kept); the
plan bounds HOW MUCH this turn carries. The model may exceed the plan only by stating a reason (recorded; legitimate long
turns such as a first complaint narrative or a strong objection stay possible). Nothing is truncated afterwards.
Candidates never see this mechanism (generation-side only)."""
from __future__ import annotations

import json
import random
import re
from pathlib import Path
from typing import Any

YES_NO = re.compile(r"(^|\s)(क्या|kya)\s.*\?|\b(ठीक है|theek hai|sahi|सही)\s*\?|\bna\s*\?|न\s*\?|\bहै ना\b|\bright\s*\?", re.I)
SLOT = re.compile(r"(कब|कितन|कौन|कहाँ|कहां|किस|क्यों|कैसे|kab|kitn|kaun|kahan|kis|kyon|kaise|which|what|when|how much|how many|"
                  r"नाम|नंबर|साल|मॉडल|variant|model|year|budget|बजट|तारीख|date|time|समय|"
                  r"எப்போது|எவ்வளவு|எந்த|என்ன|எப்ப|ఎప్పుడు|ఎంత|ఏ |ఏమి|ಯಾವಾಗ|ಎಷ್ಟು|ಯಾವ|ಏನು|എപ്പോൾ|എത്ര|ഏത്|എന്ത്|केव्हा|किती|कोणत|काय)", re.I)
# Multilingual cues (2026-11-22; ta/te/kn/ml/mr added, not native-reviewed). '?' remains the main language-agnostic signal.
CLOSING = re.compile(r"(धन्यवाद|शुक्रिया|thank|शुभ दिन|have a (good|nice)|अलविदा|bye|நன்றி|ధన్యవాదాలు|ಧನ್ಯವಾದ|നന്ദി|आभार)", re.I)
REPAIR = re.compile(r"(माफ़|माफ|sorry|दोबारा|फिर से|सुनाई नहीं|clear नहीं|समझ नहीं|repeat|மன்னிக்க|மீண்டும்|క్షమించ|మళ్ళీ|ಕ್ಷಮಿಸ|ಮತ್ತೊಮ್ಮೆ|ക്ഷമിക്ക|വീണ്ടും|पुन्हा)", re.I)
CONFIRM = r"(सही|ठीक|confirm|पक्का|correct|சரியா|சரி|సరేనా|సరైన|ಸರಿನಾ|ಸರಿ|ശരിയാണോ|ശരി|बरोबर)"


def classify_agent_turn(text: str, turn_index: int) -> str:
    t = (text or "").strip()
    if turn_index == 0:
        return "greeting_identity"
    if REPAIR.search(t) and len(t.split()) <= 25:
        return "repair_or_clarification"
    if CLOSING.search(t) and "?" not in t:
        return "closing"
    last_q = t.rsplit("।", 1)[-1] if "?" in t else ""
    if "?" in t:
        if re.search(CONFIRM, last_q, re.I):
            return "confirmation_request"
        if SLOT.search(last_q):
            return "slot_question"
        if YES_NO.search(last_q) or len(last_q.split()) <= 8:
            return "yes_no_question"
        return "open_question"
    if re.search(r"(चाहें|चाहेंगे|कर दूँ|कर दूं|option|ऑफ़र|offer|सकते हैं)", t, re.I):
        return "offer_or_proposal"
    return "information"


class TurnPlanner:
    def __init__(self, model_path: str, seed: str):
        m = json.loads(Path(model_path).read_text())["conditioning"]
        self.cond = m["p_customer_act_given_agent_act"]; self.units = m["info_units_by_customer_act"]
        self.unsol = m["p_unsolicited_given_agent_act"]; self.rng = random.Random(seed)
        self.extra_rate = 0.19        # production mean extra acts per customer turn (same annotator)

    def plan(self, agent_text: str, turn_index: int) -> dict[str, Any]:
        act = classify_agent_turn(agent_text, turn_index)
        dist = (self.cond.get(act) or {}).get("dist") or {}
        typical = [a for a, p in sorted(dist.items(), key=lambda x: -x[1]) if a != "off_topic"][:3]   # off_topic: production noise
        n_acts = 1 + (1 if self.rng.random() < self.extra_rate else 0)
        unsolicited = self.rng.random() < float(self.unsol.get(act, 0.10))
        budget = 1 if act in ("slot_question", "open_question", "confirmation_request", "yes_no_question") else 0
        if unsolicited:
            budget += 1
        return {"agent_act": act, "typical_replies": typical, "max_acts": n_acts, "unsolicited_allowed": unsolicited,
                "new_information_budget": budget, "model": "dialogue-act-model/1"}


def render(plan: dict[str, Any]) -> str:
    acts = {"answer_slot": "answer exactly what was asked", "affirm": "say yes/agree", "deny": "say no", "acknowledge": "just acknowledge",
            "ask_question": "ask your one question", "defer_or_hesitate": "hesitate or put it off", "object_or_negotiate": "object or bargain",
            "conditional_accept": "agree with a condition", "close": "close the call", "request_repeat": "ask them to repeat",
            "complain_or_narrate": "tell your problem", "give_unsolicited_info": "volunteer something"}
    typ = "; ".join(acts.get(a, a) for a in plan["typical_replies"])
    return ("HOW REAL CALLERS REPLY AT THIS MOMENT (measured on real calls): the agent's last turn was a "
            f"{plan['agent_act'].replace('_', ' ')}; callers usually {typ}. For THIS turn: do {plan['max_acts']} thing"
            f"{'s' if plan['max_acts'] > 1 else ''}, reveal at most {plan['new_information_budget']} new piece(s) of information"
            f"{'' if plan['unsolicited_allowed'] else ', and do not volunteer anything that was not asked'}. Keep everything else for "
            "later turns unless your own situation makes it truly urgent now; if you go beyond this, add \"beyond_plan\": \"<why>\" "
            "to your JSON. Choose WHAT to say yourself, from your own situation and goals.")


# ---------------------------------------------------------------- reference agent (generation-only; never in Deployer/Zen)
def classify_customer_turn(text: str) -> str:
    t = (text or "").strip()
    if not t:
        return "silence"
    if "?" in t or re.search(r"(क्या|कितना|कब|कैसे|kya|kitna|kab|kaise)\b.*$", t, re.I) and len(t.split()) <= 15:
        return "question"
    if re.search(r"(लेकिन|पर |ज़्यादा|महंगा|नहीं चाहिए|lekin|mehenga|zyada)", t, re.I):
        return "objection"
    if len(t.split()) <= 3:
        return "short_reply"
    return "statement"


def agent_plan_text(customer_text: str) -> str:
    """Desirable-strategy turn plan (INFERRED principles, labelled as such; production agents' own verbosity is not imitated).
    Measured targets: production automotive agent median 18 words; Zen reference agent 39 (Q2)."""
    k = classify_customer_turn(customer_text)
    lead = {"question": "answer the caller's question directly first",
            "objection": "acknowledge the concern briefly, then give the one fact or option that addresses it",
            "short_reply": "take the next single step the caller's reply allows",
            "statement": "respond to what the caller just said",
            "silence": "check briefly that the caller is still there"}[k]
    return ("THIS TURN (spoken; how good human agents pace a phone call): " + lead + ". Carry at most two new facts unless the "
            "caller asked for several linked ones; end with at most one question; do not restate what the caller said or what "
            "you already told them. Tool use and business rules are unchanged.")
