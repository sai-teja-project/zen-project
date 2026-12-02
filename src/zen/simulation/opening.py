"""opening-gate/1 (2026-11-26). The first caller turn of an inbound call must not imply that the agent already spoke.

Root cause: in inbound calls the caller speaks first, but its prompt showed "Heard so far ... (call connected)" followed by the
generic "Answer what you are asked if you can", so first turns came out as replies to a greeting nobody gave ("ji boliye",
"haan ji, wahi", "jaisa aapne kaha"). Fix: (1) the caller prompt says explicitly that nobody has spoken yet (FIRST_TURN_NOTE);
(2) a deterministic gate rejects such a first turn (customer_single.check -> retry) and flags it on stored traces
(validators.validate_trace -> error `opening_implies_prior_agent`).

Markers are reactions that only make sense after hearing the agent: invitations to speak back ("boliye"), references to
what the agent said or asked, and bare acknowledgements as the whole turn. Hindi (Devanagari + romanised), Marathi, Tamil,
Telugu, Kannada, Malayalam, English. A greeting ("hello", "namaste") or a statement of the caller's reason is always fine."""
from __future__ import annotations

import re

VERSION = "opening-gate/1"

FIRST_TURN_NOTE = ("Nobody has spoken yet: the call has just connected and YOU speak first. Open as a caller does (a greeting "
                   "and/or why you are calling). Do not reply to a greeting, question or statement: the agent has not said anything (so a bare 'haan', 'ji' or 'theek hai' is not an opening here).")

_ACK = r"(?:ji|haan|ha|han|haan ji|ji haan|okay|ok|जी|हाँ|हां|हो|சரி|ஆமா|సరే|అవును|ಸರಿ|ಹೌದು|ശരി|അതെ)"
_INVITE = r"(?:boliye|bolo|batao|bataiye|kahiye|बोलिए|बोलिये|बोलो|बताइए|बताइये|कहिए|सांगा|சொல்லுங்க(?:ள்)?|చెప్పండి|ಹೇಳಿ|പറയൂ|പറഞ്ഞോളൂ|go ahead|tell me)"
_REACT = [
    # an invitation to go on presupposes the agent addressed the caller -- but only as the whole turn or after an acknowledgement;
    # "price சொல்லுங்க" / "rate batao" (tell me the price) is a normal opening request (pipeline fixture, 2026-11-26)
    rf"^\W*(?:{_ACK}\W+)?{_INVITE}\W*$", rf"^\W*{_ACK}\W+{_INVITE}\b", r"\byes,? speaking\b",
    # references to what the agent said or asked
    r"\b(aapne|apne|tumne)\s+(kaha|bola|bataya|poocha|pucha|puchha)\b", r"आपने\s+(कहा|बोला|बताया|पूछा)",
    r"\b(jaisa|jo)\s+(aapne|apne)\b", r"जैसा\s+आपने|जो\s+आपने", r"तुम्ही\s+(सांगितल|विचारल)",
    r"நீங்க(ள்)?\s+(சொன்ன|கேட்ட)", r"మీరు\s+(చెప్పిన|అడిగిన)", r"ನೀವು\s+(ಹೇಳಿದ|ಕೇಳಿದ)", r"നിങ്ങൾ\s+(പറഞ്ഞ|ചോദിച്ച)",
    r"\b(as you said|you (just )?(said|asked|mentioned))\b",
]
# a whole turn that is only an acknowledgement / answer particle
_BARE = re.compile(r"^\W*(haan( ji)?|ji( haan)?|han ji|theek hai|thik hai|achha|accha|okay|ok|sahi|nahi|nahin|हाँ( जी)?|हां( जी)?|जी( हाँ)?|ठीक है|अच्छा|नहीं|"
                   r"हो|बरं|ஆமா|சரி|అవును|సరే|ಹೌದು|ಸರಿ|അതെ|ശരി|yes|no|sure)\W*$", re.I)
_RX = [re.compile(p, re.I) for p in _REACT]


def implies_prior_agent(text: str) -> list[str]:
    """Reasons the turn presupposes earlier agent speech (empty = a valid opening)."""
    t = (text or "").strip()
    out = [f"reacts to agent speech ('{m.group(0)}')" for rx in _RX if (m := rx.search(t))]
    if t and _BARE.match(t):
        out.append("a bare acknowledgement/answer as the opening turn")
    return out


def check_first_turn(texts: list[str], heard: list[str]) -> list[str]:
    """Generator gate: only applies while the caller has heard no agent speech."""
    if any(h.startswith("agent: ") for h in heard):
        return []
    hits = []
    for x in texts:
        hits += [h for h in implies_prior_agent(x) if h not in hits]
    return [f"opening: {h}; the agent has not spoken yet" for h in hits]


def trace_issues(events: list, direction: str | None) -> list[str]:
    """Trace gate: the first caller turn heard before any agent speech must be a valid opening."""
    def g(e, k):
        return e.get(k) if isinstance(e, dict) else getattr(e, k, None)
    for e in events:
        t = g(e, "type")
        if t == "agent_generated" and ((g(e, "raw_text") or g(e, "text") or "").strip()):
            return []                                                        # the agent spoke first: nothing to check
        if t == "customer_speech":
            return [f"first caller turn {g(e, 'id')}: {h}" for h in implies_prior_agent(g(e, "text") or g(e, "reference_text") or "")]
    return []


# ---- opening-gate/2 (FINAL PLAN A2/A5, v2 generation only: ZEN_V2=1)
#   outbound: the callee picks up first with a short pickup line ("हैलो?", "हाँ जी?", "कौन?"), then the agent greets
#   inbound:  the agent greets first, then the caller gives their reason
V2_VERSION = "opening-gate/2"
PICKUP = re.compile(r"^\W*(hello|hallo|helo|halo|hailo|hellow|haloo|aama|aamaa|sollunga|yaaru|yaar pesurathu|yaar pesuradhu|vanakkam|"   # v2.5 fix 8: romanised forms (romanise/1)
                    r"haan( ji)?|ha ji|ji( haan)?|kaun|kaun bol raha|boliye|bolie|ji boliye|ji bolie|हैलो|हेलो|हलो|हाँ( जी)?|हां( जी)?|जी( हाँ)?|"
                    r"जी बोलिए|बोलिए|कौन|कौन बोल रहा|ஹலோ|ஆமா|சொல்லுங்க|யாரு|யார் பேசுறது|வணக்கம்)\W*(\s+\W*(hello|halo|haan|ji|boliye|bolie|kaun|sollunga|aama|हैलो|जी|बोलिए|कौन|ஹலோ|சொல்லுங்க|யாரு|யார் பேசுறது|ஆமா|வணக்கம்|yaaru|vanakkam|हेलो|हलो|हाँ|हां)\W*)?$", re.I)
MAX_PICKUP_WORDS = 4


def profile() -> dict | None:
    """engine-profiles/1: the active profile (ZEN_PROFILE), or None for v1.x behaviour. ZEN_V2=1 is read as zen-v2 (compat)."""
    import os
    import yaml
    from zen.paths import PROMPTS
    name = os.environ.get("ZEN_PROFILE") or ("zen-v2" if os.environ.get("ZEN_V2") == "1" else None)
    if not name:
        return None
    ps = yaml.safe_load((PROMPTS.parent / "registries/engine_profiles.yaml").read_text())["profiles"]
    if name not in ps:
        raise ValueError(f"unknown ZEN_PROFILE {name!r}; one of {sorted(ps)}")
    return {"name": name, **ps[name]}


def is_gold() -> bool:
    """GOLD engine switch (amendment 26): the active profile's `gold: true` (profile zen-v3-gold). The old env ZEN_V3_GOLD=1 is a deprecated
    compatibility shim kept so stored scripts and tests keep working; new runs select the profile only."""
    import os
    p = profile()
    return bool(p and p.get("gold")) or os.environ.get("ZEN_V3_GOLD") == "1"


# the generation environment every v2/v3 component runs under (runner, exposure map, tests): ONE place
PROFILE_ENV = {"ZEN_DOMAIN_CONTRACTS": "3", "ZEN_EVAL_CONTRACTS": "2", "ZEN_ANCHOR_FIX": "1", "ZEN_ANCHOR_MODE": "persistent",
               "ZEN_VALIDATOR_FIX": "1", "ZEN_CHECK_LINT": "1", "ZEN_REASONING_BUDGET": "1"}   # per-role reasoning budgets (author off, judge off)


def v2_on() -> bool:
    return profile() is not None


def order_issues(events: list, direction: str | None) -> list[str]:
    """opening-gate/2 on stored events: who speaks first and what the first two speech turns are."""
    def g(e, k):
        return e.get(k) if isinstance(e, dict) else getattr(e, k, None)
    sp = [e for e in events if g(e, "type") in ("agent_generated", "customer_speech")
          and ((g(e, "raw_text") or g(e, "text") or g(e, "reference_text") or "").strip())]
    if not sp:
        return ["no speech in the call"]
    first = sp[0]; txt = lambda e: (g(e, "reference_text") or g(e, "text") or g(e, "raw_text") or "").strip()
    if direction == "inbound":
        if g(first, "type") != "agent_generated":
            return [f"inbound: the caller spoke ({g(first, 'id')}) before the agent greeted"]
        return []
    if direction == "outbound":
        if g(first, "type") != "customer_speech":
            return [f"outbound: the agent spoke ({g(first, 'id')}) before the callee picked up"]
        out = []
        if len(txt(first).split()) > MAX_PICKUP_WORDS or not PICKUP.match(txt(first)):
            out.append(f"outbound: first callee turn {g(first, 'id')} is not a pickup line (<= {MAX_PICKUP_WORDS} words: hello / haan ji / kaun)")
        if len(sp) < 2 or g(sp[1], "type") != "agent_generated":
            out.append("outbound: the agent's greeting does not follow the pickup line")
        return out
    return [f"unknown direction {direction!r}"]
