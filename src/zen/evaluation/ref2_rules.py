"""ref2-good-call/1 (REF-2, owner 2026-11-30): the good-call rules, fixed in code BEFORE any REF-2 result was computed (committed
first). No LLM grading. Each rule returns True when the call PASSES; every rule is applied to every call so the report can show how many
calls each rule removes on its own and in sequence. Rules are never loosened to reach a count (owner).

A call is a list of (role, text) turns, role in {"agent", "caller"}, plus duration in seconds (None when the extract has none) and an
optional outcome field."""
from __future__ import annotations

import re

VERSION = "ref2-good-call/1"
MIN_DUR, MAX_DUR = 45, 900          # seconds: connected and plausible (extract_prod_interactions quality gate)
MIN_AGENT, MIN_CALLER = 4, 4        # turns: a conversation, not a voicemail / instant hang-up
LOOP_MAX_REPEAT = 3                 # an identical (normalised) agent turn said 3+ times is a loop
LOOP_MAX_SHARE = 0.20               # or more than 20% of agent turns are repeats

CLOSING = re.compile(r"धन्यवाद|शुक्रिया|dhanyavaad|dhanyawad|shukriya|thank you|thanks|have a (?:nice|good|great) day|bye\b|अलविदा|"
                     r"आपका दिन शुभ|नमस्ते|namaste|नन्री|நன்றி|நன்றிங்க|thanks?ங்க|போய்ட்டு வாங்க|வணக்கம்|end_call", re.I)
HELLO_ONLY = re.compile(r"^\s*(?:hello|hallo|हेलो|हैलो|हलो|ஹலோ|ஹல்லோ)[\s?.!,]*(?:(?:hello|हेलो|हैलो|ஹலோ)[\s?.!,]*)*$", re.I)
COMPLAINT = re.compile(r"robot|रोबोट|ரோபோ|machine से|मशीन से|samajh nahi aa|समझ नहीं आ|kya bol rah|क्या बोल रह|बकवास|bakwas|pagal|पागल|"
                       r"बेकार|bekaar|human से|insaan se|इंसान से|real person|असली आदमी|"
                       r"புரியல|புரியலை|என்ன சொல்றீங்க|மனுஷங்க கிட்ட|ஆள் கிட்ட பேசணும்|சும்மா", re.I)
BAD_OUTCOME = re.compile(r"fail|angry|anger|abus|escalat\w* .*anger|irate", re.I)


def _norm(t: str) -> str:
    return " ".join(re.sub(r"[^\w\s]", " ", (t or "").lower()).split())


def r1_connected(turns, duration) -> bool:
    a = sum(1 for r, t in turns if r == "agent" and t.strip()); c = sum(1 for r, t in turns if r == "caller" and t.strip())
    dur_ok = duration is None or MIN_DUR <= float(duration) <= MAX_DUR
    return dur_ok and a >= MIN_AGENT and c >= MIN_CALLER


def r2_natural_end(turns, duration=None) -> bool:
    ag = [t for r, t in turns if r == "agent" and t.strip()]
    if not ag or not any(CLOSING.search(t) for t in ag[-2:]): return False
    last = next((t for r, t in reversed(turns) if t.strip()), "")
    last_role = next((r for r, t in reversed(turns) if t.strip()), None)
    return not (last_role == "caller" and HELLO_ONLY.match(last))


def r3_no_loop(turns, duration=None) -> bool:
    ag = [_norm(t) for r, t in turns if r == "agent" and _norm(t)]
    if not ag: return False
    from collections import Counter
    c = Counter(ag); rep = sum(v - 1 for v in c.values())
    return max(c.values()) < LOOP_MAX_REPEAT and rep / len(ag) <= LOOP_MAX_SHARE


def r4_no_complaint(turns, duration=None) -> bool:
    return not any(r == "caller" and COMPLAINT.search(t) for r, t in turns)


def r5_outcome(outcome) -> bool | None:
    """None when the extract has no outcome field (rule not applicable, counted as such)."""
    if outcome is None: return None
    return not BAD_OUTCOME.search(str(outcome))


RULES = [("R1_connected_plausible_length", r1_connected), ("R2_natural_end", r2_natural_end),
         ("R3_no_excessive_loop", r3_no_loop), ("R4_no_complaint_about_agent", r4_no_complaint)]


def evaluate(turns, duration, outcome=None) -> dict:
    out = {name: bool(fn(turns, duration)) for name, fn in RULES}
    out["R5_outcome_not_failed_or_angry"] = r5_outcome(outcome)
    out["good"] = all(out[n] for n, _ in RULES) and out["R5_outcome_not_failed_or_angry"] is not False
    return out
