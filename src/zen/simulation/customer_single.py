"""customer-single/1 (2026-11-24, C+ phase 0): ONE structured customer request per turn, replacing listen + turn + realise.
Flag: ZEN_CUSTOMER_MODE=single (default "multi" = unchanged behaviour). Model: the `customer` profile in the run config (default Sonnet).

The customer receives its private facts, only the PLAYED agent text, and environment turn draws (length bucket from the
target production cohort, a disclosure budget, allowed noise acts). Code, not the model, checks the result; at most 2
retries. Recognition is deterministic (channel_det.DeterministicRealiser).

Barge-in (configs/simulation/customer_single.yaml): same clause boundaries and playback rules as the multi mode; a seeded draw
replaces the per-boundary listen request. A drawn interruption costs one customer request, which IS that customer turn."""
from __future__ import annotations

import json
import random
import re
from pathlib import Path
from typing import Any

VERSION = "customer-single/1"
MAX_RETRIES = 2
TOLERANCE = 0.35                       # relative slack on a length bucket; at least +-1 word
ACTS = ["answer", "ask", "acknowledge", "refuse", "correct", "disclose", "object", "clarify", "postpone", "confirm", "greet",
        "close", "silent", "hang_up", "other", "hold", "self_correct", "ask_repeat", "several_details", "topic_return", "side_question",
        "haggle", "irritation", "abuse", "fraud_suspicion", "refuse_otp_or_details", "ask_for_human", "call_me_later", "not_interested"]
NOISE = ["none", "filler", "false_start", "repetition"]
SCHEMA = {"type": "object", "additionalProperties": False,
          "required": ["perceived_agent_act", "chosen_act", "disclosed_slots", "clean_speech", "spoken_latin", "intention"],
          "properties": {"perceived_agent_act": {"type": "string"}, "chosen_act": {"type": "string", "enum": ACTS},
                         "disclosed_slots": {"type": "array", "items": {"type": "string"}},
                         "clean_speech": {"type": "string"}, "spoken_latin": {"type": "string"},
                         # needed by the opportunity ledger (realised()): the id of the intention this turn acts on
                         "intention": {"type": "string"}}}
BUCKETS = Path(__file__).resolve().parents[3] / "registries/empirical/customer_turn_buckets_automotive_v1.json"

# what the agent asks for -> slot name (coarse; Hindi Devanagari, romanised Hindi, English)
SLOTS = {"name": r"नाम|\bnaam\b|\bname\b|किससे बात|kis ?se baat", "registration": r"रजिस्ट्रेशन|गाड़ी (का )?नंबर|gaadi (ka )?number|registration|vehicle number",
         "booking_ref": r"बुकिंग (नंबर|आईडी|id)|booking (number|id|reference)|reference|रेफ़?रेंस", "date": r"तारीख|किस दिन|कब\b|\bkab\b|which day|date",
         "time": r"समय|कितने बजे|टाइम|\btime\b|slot|स्लॉट|kitne baje", "phone": r"मोबाइल|फोन नंबर|फ़ोन नंबर|phone|mobile|contact number",
         "amount": r"कितना|कितने रुप|बजट|budget|amount|kitna", "vehicle": r"कौन ?सी (गाड़ी|कार)|मॉडल|model|variant|वेरिएंट",
         "location": r"कहाँ|कहां|लोकेशन|location|address|पता बता|kahan", "problem": r"क्या (समस्या|दिक्कत|परेशानी|हुआ)|problem|issue|दिक्कत|शिकायत",
         "confirmation": r"ठीक है|कन्फर्म|confirm|सही है|theek hai|करूँ|करूं|kar doon", "preference": r"पसंद|चाहेंगे|चाहते|prefer|chahenge",
         "authorisation": r"(अकाउंट|account) होल्डर|account holder|authori[sz]ed", "reason": r"कैसे मदद|किस सिलसिले|how (can|may) i help|kaise madad|वजह|कारण|reason"}


def guard() -> str:
    """ZEN_CUSTOMER_GUARD. "full" (default): unchanged, style findings force rewrites. "integrity" (customer-guard/1): only integrity
    failures force a rewrite; length, disclosure-keyword and budget findings are recorded. Cause (cplus-batch2 investigation): 37 of 115
    turns were rewritten, and the keyword list rejected callers answering what the agent had just asked (RSA call: the caller
    offered the registration and was made to withhold it)."""
    import os
    g = os.environ.get("ZEN_CUSTOMER_GUARD", "full")
    if g not in ("full", "integrity"):
        raise ValueError(f"unknown ZEN_CUSTOMER_GUARD {g!r}")
    return g


def length_mode() -> str:
    """ZEN_CUSTOMER_LENGTH. "legacy" (default). "heldout" (caller-length/2): the length draw follows the held-out automotive distribution and is
    shown as a hint; a miss is recorded, never rewritten (guard=integrity)."""
    import os
    m = os.environ.get("ZEN_CUSTOMER_LENGTH", "legacy")
    if m not in ("legacy", "heldout"):
        raise ValueError(f"unknown ZEN_CUSTOMER_LENGTH {m!r}")
    return m


def grounding() -> str:
    """ZEN_GROUNDING. "off" (default). "cards": caller length and behaviour tendencies follow the abstract card for the call phase (grounding-cards/1).
    "draws": the card's phase rates are drawn per turn (short acknowledgement, length) and shown as this turn's reply size; never a rewrite."""
    import os
    m = os.environ.get("ZEN_GROUNDING", "off")
    if m not in ("off", "cards", "draws", "enforced"):
        raise ValueError(f"unknown ZEN_GROUNDING {m!r}")
    return m


CLOSING = re.compile(r"धन्यवाद|शुक्रिया|दिन शुभ|और कुछ|कुछ और|thank", re.I)


def phase_of(turn: int, agent_played: str) -> str:
    return "opening" if turn < 2 else "closing" if CLOSING.search(agent_played or "") else "middle"


def phase_card(phase: str) -> dict:
    import yaml
    c = yaml.safe_load((BUCKETS.parents[1] / "grounding/behaviour_pooled_v2.yaml").read_text())
    return c["phases"][phase]


def card_text(phase: str) -> str:
    c = phase_card(phase); pc = lambda k: round(100 * c[k])
    return (f"At this point of such calls, of real callers: {pc('ack_only')}% only acknowledge, {pc('contains_number')}% give a number. "
            "Real callers rarely ask questions (about 5% of their turns): usually answer, state or acknowledge instead. "
            "Do what fits you and this moment. ")


TARGET = Path(__file__).resolve().parents[3] / "configs/simulation/caller_length_target.yaml"


def ES_length_on() -> bool:
    import os
    return os.environ.get("ZEN_CALL_LENGTH", "0") in ("1", "soft")      # soft (owner 2026-11-24): brevity wins; no forced stay, second needs keep the drawn length


def early_end(draw: dict, act: str, agent_played: str) -> list[str]:
    """The caller may not end before the drawn target; an agent that closes ends the call anyway."""
    return (["it is too early for you to end the call: stay on the line and raise what is still open for you, or a small related need"]
            if draw.get("short") and __import__("os").environ.get("ZEN_CALL_LENGTH") != "soft" and act in ("hang_up", "close") else [])


def length_miss(say: str, draw: dict, act: str) -> list[str]:
    """Why this turn missed its drawn size (enforced mode). silent/hang_up have no size; one word over or under is not a miss."""
    if not draw.get("enforced") or act in ("silent", "hang_up"):
        return []
    n, lo, hi = len(say.split()), draw["length"]["lo"], draw["length"]["hi"]
    out = [f"{n} words; this turn is {lo}-{hi} words"] if n > hi + (0 if hi <= 3 else 1) or n < lo - 1 else []
    from zen.qa.production_grounding import QUESTION
    return out + (["you asked a question; this turn states or answers"] if QUESTION.search(say) and not draw["asks"] and not draw.get("move") and act not in ("ask_repeat", "clarify") else [])


def draw_text(draw: dict) -> str:
    """The drawn reply size as an instruction the caller may still override when the moment needs it (recorded, never rewritten)."""
    hi = draw["length"]["hi"]
    out = ("This turn, only acknowledge ('haan', 'ji', 'theek hai', 'achha'), unless they asked for something an acknowledgement cannot answer; then give just that, in a word or two. "
           if draw["ack"] else f"This turn is short: at most {hi} words. Give just the answer, no full sentence, no reason, no pleasantry. " if hi <= 3 else "")
    if draw.get("move") == "reask":
        out = "You did not catch what they just said: ask them to say it again, in a few words. "
    elif draw.get("move") == "hello":
        out = "You are not sure they can hear you: check the line ('हैलो?', 'आवाज़ आ रही है?'). "
    elif draw.get("move") == "lang_now":
        out = "Now ask them to continue in English (your own reason), and say this turn in English only. "
    elif draw.get("move") == "lang_on":
        out = "You are speaking English now: say this turn in English only, about what they just said. "
    elif draw.get("move") == "second_need":
        out = ("Before the call ends, bring up one more small thing of your own" + (f": {draw['second']}. " if draw.get("second") else ", related to your vehicle or this business, or drift briefly to something on your mind. "))
    elif draw.get("back"):
        out = "You were silent for a few seconds (your own ordinary reason); you come back briefly ('हाँ, बोलिए'). "
    if draw.get("used_turns", 0) >= draw.get("turn_target", 99):
        out += "You have talked long enough: once your matter is settled or going nowhere, close. "
    return out + ("" if draw["asks"] or draw.get("move") else "Do not ask anything this turn unless you really cannot go on without it. ")


def load_buckets() -> list[dict]:
    f = BUCKETS.with_name("customer_turn_buckets_heldout_v1.json") if length_mode() == "heldout" else BUCKETS
    return json.loads(f.read_text())["buckets"]


def may_switch_language(sit) -> bool:
    """The situation contains a language-switch intention, so whole English turns are legitimate."""
    return any(i.get("id") == "OD-PX.LANG_SWITCH" for i in sit.customer.intentions)


def speech_form(say: str, lat: str, english_ok: bool = False) -> list[str]:
    """speech-form/1: clean speech is native or mixed script, and an identifier is the same number in both forms. One-word English
    acknowledgements are fine."""
    from zen.validation.spoken_numbers import heard_values
    out = []
    if not english_ok and len(say.split()) > 1 and not re.search(r"[\u0900-\u0dff]", say):
        out.append("clean_speech must write Hindi words in Devanagari (English words may stay in Latin)")
    ids = [re.sub(r"\D", "", x) for x in re.findall(r"\d(?:[\d -]*\d)", lat)]
    ids = [x for x in ids if len(x) >= 4]
    spoken = "".join(str(int(v)) for v, _ in heard_values(say) if v == int(v)); word_digits = _digit_words(say)
    for x in ids:
        if spoken and len(spoken) >= 4 and x not in (spoken, word_digits) and x not in spoken and x not in word_digits and str(int(x)) not in spoken:
            out.append("the number you say and the number in spoken_latin are different")
    return out


_DW = {w: d for d, ws in {"0": "शून्य ज़ीरो जीरो zero", "1": "एक one", "2": "दो two", "3": "तीन three", "4": "चार four", "5": "पाँच पांच five", "6": "छह छः छे six", "7": "सात seven", "8": "आठ eight", "9": "नौ nine"}.items() for w in ws.split()}


def _digit_words(t: str) -> str:
    return "".join(_DW.get(w.strip(",.…!?"), "") for w in t.split())


ACT_CONFIG = Path(__file__).resolve().parents[3] / "configs/simulation/caller_acts.yaml"


def caller_acts() -> dict[str, dict]:
    import yaml
    return yaml.safe_load(ACT_CONFIG.read_text())["acts"]


def offer(sit, turn: int, agent_played: str = "") -> str | None:
    """At most one extra act OFFERED this turn (seeded, designed rates). Hard-to-read played tokens raise ask_repeat (F10 proxy:
    without agent audio the caller cannot really mishear them)."""
    rng = random.Random(f"{sit.id}|{sit.seed}|{VERSION}|act|{turn}"); u = rng.random(); acc = 0.0
    hard = bool(re.search(r"[A-Za-z]{2,}[- ]?\d{2,}|\d{6,}", agent_played or ""))
    for a, c in caller_acts().items():
        acc += c["rate"] * (3 if hard and a == "ask_repeat" else 1)
        if u < acc:
            return a
    return None


def draws(sit, turn: int, agent_played: str = "") -> dict[str, Any]:
    """Seeded environment draws for one turn; no model, no access to agent-private information."""
    rng = random.Random(f"{sit.id}|{sit.seed}|{VERSION}|{turn}")
    if grounding() == "enforced":
        import yaml
        c = yaml.safe_load(TARGET.read_text()); bk = c["buckets"]; b = rng.choices(bk, [x["p"] for x in bk])[0]
        a = random.Random(f"{sit.id}|{sit.seed}|{VERSION}|ack|{turn}").random() < c["ack_given_short"] and b["hi"] <= 3
        from zen.simulation import event_schedule as ES
        mv = random.Random(f"{sit.id}|{sit.seed}|{VERSION}|mv|{turn}").random(); m = ES.cfg()["moves"] if ES.on() else {"reask": 0, "hello": 0}
        extra = {"move": "reask" if mv < m["reask"] else "hello" if mv < m["reask"] + m["hello"] else None, "turn_target": ES.turn_target(f"{sit.id}|{sit.seed}")} if ES.on() and turn > 1 else {}
        return {**extra, "phase": phase_of(turn, agent_played), "enforced": c["version"], "ack": a, "asks": random.Random(f"{sit.id}|{sit.seed}|{VERSION}|q|{turn}").random() < c["question_rate"],
                "length": {"lo": b["lo"], "hi": b["hi"]}, "disclosure_budget": rng.choices([0, 1, 2], [0.6, 0.3, 0.1])[0], "noise_allowed": ["none"] if b["hi"] <= 3 else rng.choices([["none"], ["none", "filler"], ["none", "false_start", "repetition"]], [0.7, 0.2, 0.1])[0]}
    bk = phase_card(phase_of(turn, agent_played))["length_buckets"] if grounding() != "off" else load_buckets()
    b = rng.choices(bk, [x["p"] for x in bk])[0]
    if grounding() == "draws":
        a = random.Random(f"{sit.id}|{sit.seed}|{VERSION}|ack|{turn}").random() < phase_card(phase_of(turn, agent_played))["ack_only"]
        extra = {"ack": a, "asks": random.Random(f"{sit.id}|{sit.seed}|{VERSION}|q|{turn}").random() < phase_card(phase_of(turn, agent_played))["question"]}
        if a:
            b = {"lo": 1, "hi": 3}
    else:
        extra = {}
    return {**extra, **({"phase": phase_of(turn, agent_played)} if grounding() != "off" else {}), "length": {"lo": b["lo"], "hi": b["hi"]}, "disclosure_budget": rng.choices([0, 1, 2], [0.6, 0.3, 0.1])[0],
            "noise_allowed": rng.choices([["none"], ["none", "filler"], ["none", "false_start", "repetition"]], [0.7, 0.2, 0.1])[0]}


CONFIG = Path(__file__).resolve().parents[3] / "configs/simulation/customer_single.yaml"
OLD_MODE = {"decisions": 551, "interrupt": 20, "backchannel": 47}      # measured on stored multi-mode calls (see the config)
CALIBRATION = Path(__file__).resolve().parents[3] / "registries/empirical/interruption_calibration_2026-11.json"


def barge_in_rates(cfg: dict | None = None) -> dict[str, Any]:
    """Per decision point: {interrupt, backchannel, source}."""
    import yaml
    c = cfg if cfg is not None else yaml.safe_load(CONFIG.read_text())["barge_in"]
    old = {k: OLD_MODE[k] / OLD_MODE["decisions"] for k in ("interrupt", "backchannel")}
    src = c.get("source", "old_mode")
    if src == "old_mode":
        return {**old, "source": src}
    if src == "fixed":
        r = {"interrupt": c.get("interrupt_rate"), "backchannel": c.get("backchannel_rate")}
        if any(not isinstance(v, (int, float)) or not 0 <= v <= 1 for v in r.values()) or sum(r.values()) > 1:
            raise ValueError("barge_in.source fixed needs interrupt_rate and backchannel_rate in [0, 1]")
        return {**r, "source": src}
    if src == "calibration":
        n = c.get("assistant_messages")
        if not n:
            raise ValueError("barge_in.source calibration needs assistant_messages: the calibration file has no denominator")
        k = json.loads(CALIBRATION.read_text())["classification"]["substantive_speech (genuine barge-in candidate)"]["messages"]
        return {"interrupt": min(1.0, k / n), "backchannel": old["backchannel"], "source": f"calibration {k}/{n} per assistant message"}
    raise ValueError(f"unknown barge_in.source {src!r}")


async def listen(cust, line: str, turn: int) -> dict:
    """Seeded reaction at the multi mode's clause boundaries. Only the played prefix ever reaches a customer request."""
    from zen.simulation.engine import decision_points, segments
    rates = barge_in_rates(); segs = segments(line)
    for i in decision_points(segs):
        u = random.Random(f"{cust.sit.id}|{cust.sit.seed}|{VERSION}|bargein|{turn}|{i}").random()
        prefix = " ".join(segs[:i + 1])
        if getattr(cust, "force_cut", None) and cust.force_cut(turn):      # event-schedule/1
            u = -1.0
        if u < rates["interrupt"]:
            d = await react(cust, turn, cut_prefix=prefix)
            if d["mode"] != "reply" or not d["utterance"]:
                continue                                   # the customer chose not to speak: playback goes on
            rest = " ".join(segs[i + 1:])
            return {**d, "mode": "interrupt", "interrupt_after_words": len(prefix.split()), "at_words": len(prefix.split()),
                    "reason": f"environment draw ({rates['source']})", "consequential": bool(re.search(r"\d|\?", rest))}
        if u < rates["interrupt"] + rates["backchannel"]:
            return {"mode": "backchannel", "utterance": "हाँ", "at_words": len(prefix.split()), "reason": f"environment draw ({rates['source']})"}
    return {"mode": "listen"}


def asked_slots(agent_played: str) -> set[str]:
    return {s for s, rx in SLOTS.items() if re.search(rx, agent_played or "", re.I)}


def motivated_slots(sit, acted: set[str]) -> set[str]:
    """Slots an open intention or the caller's own reason gives them cause to raise unprompted."""
    txt = sit.customer_reason_for_call + " " + " ".join(f"{i.get('what')} {i.get('when')}" for i in sit.customer.intentions if i.get("id") not in acted)
    return asked_slots(txt) | {"problem", "reason"}


def _values(text: str) -> set[str]:
    from zen.validation.validators import entities
    return {x.lower() for x in entities(text, heard=True)}


def allowed_values(private: dict, heard: list[str]) -> set[str]:
    return _values(json.dumps(private, ensure_ascii=False)) | _values("\n".join(heard))


def _has_number_words(text: str) -> bool:
    from zen.validation.spoken_numbers import spoken_values
    return bool(spoken_values(text)) or bool(re.search(r"\b(zero|double|triple|one|two|three|four|five|six|seven|eight|nine)\b|शून्य|डबल", text, re.I))


def check(d: dict, *, private: dict, heard: list[str], agent_played: str, draw: dict, motivated: set[str], first_turn: bool = False) -> dict[str, list[str]]:
    """Deterministic checks. `hard` problems are integrity failures; `soft` problems (length) are kept, recorded, after retries."""
    hard, soft = [], []
    miss = [k for k in SCHEMA["required"] if k not in d]
    if miss:
        return {"hard": [f"missing fields {miss}"], "soft": []}
    if first_turn:                                       # opening-gate/1: nothing may presuppose agent speech before the agent spoke
        from zen.simulation.opening import check_first_turn
        hard += check_first_turn([str(d.get("clean_speech") or ""), str(d.get("spoken_latin") or "")], heard)
    if d["chosen_act"] not in ACTS:
        hard.append(f"bad chosen_act {d['chosen_act']!r}")
    for k in ("clean_speech", "spoken_latin"):
        if not isinstance(d[k], str):
            hard.append(f"{k} must be a string")
    if not isinstance(d["disclosed_slots"], list) or any(x not in SLOTS for x in d["disclosed_slots"]):
        hard.append(f"disclosed_slots must use only: {sorted(SLOTS)}")
    if hard:
        return {"hard": hard, "soft": soft}
    say, lat = d["clean_speech"].strip(), d["spoken_latin"].strip()
    quiet = d["chosen_act"] in ("silent", "hang_up")
    if not say and not quiet:
        hard.append("empty clean_speech")
    if bool(say) != bool(lat):
        hard.append("clean_speech and spoken_latin must both be present or both empty")
    if d["chosen_act"] == "silent" and say:
        hard.append("silent turn must not speak")
    if any(m in say + lat for m in ('{"', "<invoke", "chosen_act", "state_update")):
        hard.append("internal markup in speech")
    if re.search(r"[ऀ-෿]", lat):
        hard.append("spoken_latin must be in Latin script")
    if re.search(r"\d", say):
        hard.append("clean_speech must have NO digits: write numbers the way people say them (words; IDs one digit or a pair at a time)")
    known = allowed_values(private, heard)
    known_digits = [re.sub(r"\D", "", x) for x in known]
    new = [n for n in (re.sub(r"\D", "", x) for x in re.findall(r"\d[\d,]*(?:[ -]\d{1,2}(?!\d))*", lat)) if len(n) >= 2 and n.lstrip("0")
           and not any(n in k for k in known_digits) and str(int(n)) not in known]
    if new:
        hard.append(f"{len(new)} number(s)/identifier(s) not in your own facts and not heard on the call")
    # SLOTS is a coarse keyword list, so a miss is a style signal, not an integrity failure (2026-11-24 smoke: it killed a call):
    # it triggers retries, then is recorded (soft_off_target). A question by the agent covers one slot.
    over = set(d["disclosed_slots"]) - asked_slots(agent_played)
    if over and re.search(r"[?？]", agent_played or ""):
        over = set(sorted(over)[1:])
    unmot = over - motivated
    if unmot:
        soft.append(f"disclosed {sorted(unmot)}: neither asked nor motivated")
    if len(over) > draw["disclosure_budget"] and not first_turn:
        soft.append(f"volunteered {len(over)} slots; budget is {draw['disclosure_budget']}")
    n = len(say.split()); lo, hi = draw["length"]["lo"], draw["length"]["hi"]
    if re.search(r"\d{3,}", lat) and not _has_number_words(say):
        soft.append("the number in spoken_latin is not spoken in clean_speech")
    if say and not (lo - max(1, TOLERANCE * lo) <= n <= hi + max(1, TOLERANCE * hi)):
        soft.append(f"{n} words; target {lo}-{hi}")
    return {"hard": hard, "soft": soft}


RULES = """
You speak once per turn. Reply with ONLY a JSON object:
{"perceived_agent_act": "<what the agent just did, in a few words>", "chosen_act": one of %s,
 "disclosed_slots": [which of these your words give away now: %s], "clean_speech": "<exactly what you say aloud: Hindi in Devanagari, English words in Latin; NO digits>",
 "spoken_latin": "<the same words as a phone speech recogniser writes them: ONLY a-z letters, never Devanagari; numbers as digits. Example: clean_speech "हाँ, तीन बजे ठीक है" -> spoken_latin "haan 3 baje theek hai">",
 "intention": "<id of one of your own intentions this turn acts on, or empty string>"}
HOW CALLERS SAY NUMBERS: in words, never digits. Reference and vehicle numbers one digit or a pair at a time ("चार पाँच शून्य सात",
"पैंतालीस zero सात", "double five"), sometimes with a pause "…" in the middle; amounts as "डेढ़ लाख", "ढाई हज़ार", "साढ़े नौ हज़ार"; dates and
times loosely ("कल", "परसों शाम", "तीन बजे के बाद"). Small fillers and restarts ("अम्म", "मतलब", "वो… वो") only when noise is allowed.
Use silent or hang_up with empty speech to say nothing. Say only what the agent asked for or what you have your own reason
to raise. Never state a number, date, name or reference that is not in your situation or was not said on this call.""" % (ACTS, sorted(SLOTS))


def system_prompt(customer_system: str, exemplars: str) -> str:
    """Stable for the whole call (cacheable): persona, guidance, exemplars, output contract."""
    i = customer_system.find("On each turn you receive")
    j = customer_system.find("Output ONLY one JSON object")
    head, how = (customer_system[:i], customer_system[i:j]) if 0 <= i < j else (customer_system, "")
    return head + ("\n" + exemplars if exemplars else "") + "\n" + how + RULES


def messages(heard: list[str], intentions: list[dict], acted: set[str], draw: dict, cutting_in: bool = False, layers: str = "", offered: str | None = None) -> list:
    from zen.schemas.checkpoint import Message
    open_ = [f"- {i.get('id')}: {i.get('what')} (why: {i.get('why')}; when: {i.get('when')})" for i in intentions if i.get("id") not in acted]
    tail = ("Heard so far (agent = what actually reached you):\n" + ("\n".join(heard[-40:]) or "(call connected)") +
            ("" if any(h.startswith("agent: ") for h in heard) else "\n\n" + __import__("zen.simulation.opening", fromlist=["x"]).FIRST_TURN_NOTE) +
            ("\n\nThings you mean to do, if their moment comes (you may also decide not to):\n" + "\n".join(open_) if open_ else "") +
            (f"\n\n{layers}" if layers else "") +
            (f"\n\nYou might this time {caller_acts()[offered]['text']} (chosen_act \"{offered}\"), but ONLY if it fits your situation and what you just heard; otherwise ignore this." if offered else "") +
            ("\n\nSay as much or as little as this moment calls for; real callers are usually brief, sometimes one word, occasionally long. "
             + ("Answer what you are asked if you can. " if any(h.startswith("agent: ") for h in heard) else "") + "If something is going nowhere, react as you would. "
             + (f"This time roughly {draw['length']['lo']}-{draw['length']['hi']} words, if that fits; a bare 'haan', 'ji' or 'theek hai' is normal, and a goodbye is a few words. "
                if length_mode() == "heldout" or grounding() != "off" else "") + (draw_text(draw) if "ack" in draw else card_text(draw["phase"]) if draw.get("phase") else "") if guard() == "integrity" else
            f"\n\nThis turn: about {draw['length']['lo']}-{draw['length']['hi']} words; you may volunteer at most {draw['disclosure_budget']} "
            f"thing(s) not asked for; speech noise allowed: {', '.join(draw['noise_allowed'])}. ") + ("You cut in now, while the agent is still speaking (the line above is all you have heard of it)." if cutting_in else "Your turn now."))
    return [Message(role="user", content=tail)]


def layer_text(cust, heard: list[str]) -> str:
    """The existing conversational layers, switched by the SAME settings as the multi mode: the production dialogue-act
    planner (ZEN_ACT_MODEL) and the production-call skill library (ZEN_REALIZE). Colloquial guidance (guidance/1) is already
    in the stable system prompt, and production exemplars (ZEN_CUSTOMER_EXEMPLARS) follow it."""
    from zen.simulation import engine as E
    out, act = [], "information"
    if E.ACT_MODEL:
        from zen.simulation.dialogue_acts import render
        last = next((h[7:] for h in reversed(heard) if h.startswith("agent: ")), "")
        plan = cust.planner.plan(last, max(0, sum(h.startswith("agent: ") for h in heard) - 1))
        act = plan["agent_act"]; out.append(re.sub(r"; if you go beyond this, add .*?to your JSON\.", ".", render(plan)))     # no such field in this schema
    if E.REALIZE:
        from zen.simulation.realization import menu_text
        out.append(menu_text(cust.skills, act))
    return "\n\n".join(out)


async def react(cust, turn: int, cut_prefix: str | None = None) -> dict:
    """Drop-in for Customer.react: returns {mode, utterance, spoken_latin, ...}."""
    from zen.providers.base import LLMRequest
    from zen.schemas.checkpoint import Message
    from zen.simulation.engine import MalformedParticipantOutput, _json, _sha
    sit, rec = cust.sit, cust.rec
    system = system_prompt(cust.system, cust.exemplars)
    heard = cust.heard + ([f"agent: {cut_prefix} —"] if cut_prefix else [])
    agent_played = cut_prefix or next((h[7:] for h in reversed(cust.heard) if h.startswith("agent: ")), "")
    draw = draws(sit, turn, agent_played)
    off = offer(sit, turn, agent_played) if guard() == "full" else None; draw = {**draw, "offer": off}
    if draw.get("enforced"):
        draw["used_turns"] = sum(h.startswith("you: ") for h in cust.heard)
        import os
        if ES_length_on() and may_switch_language(sit) and not cut_prefix and draw["used_turns"] >= 2:      # scheduled language switch (the caller ignored it as a mere intention)
            draw.update({"move": "lang_now" if not getattr(cust, "switched", False) else "lang_on", "ack": False}); cust.switched = True
            if draw["length"]["hi"] < 5: draw["length"] = {"lo": 4, "hi": 10}
        if ES_length_on() and draw.get("turn_target") and not draw.get("move") and draw["used_turns"] < draw["turn_target"] - 1:
            draw["short"] = True
            if (draw.get("phase") == "closing" or draw["used_turns"] in (3, 6, 9)) and getattr(cust, "replans", 0) < 3:       # call-length/1: re-plan instead of ending short
                cust.replans = getattr(cust, "replans", 0) + 1
                todo = [i for i in sit.customer.intentions if i.get("id") not in cust.acted]
                draw.update({"move": "second_need", **({} if os.environ.get("ZEN_CALL_LENGTH") == "soft" else {"length": {"lo": 5, "hi": 12}}), "ack": False, "second": (todo[0].get("what") if todo else "")})
        if getattr(cust, "was_away", False):
            draw["back"] = True; cust.was_away = False
    msgs = messages(heard, sit.customer.intentions, cust.acted, draw, cutting_in=bool(cut_prefix), layers=layer_text(cust, heard), offered=off)
    mot = motivated_slots(sit, cust.acted)
    first = not any(h.startswith("you: ") for h in cust.heard)
    for k in range(MAX_RETRIES + 1 + (int(__import__("os").environ.get("ZEN_LENGTH_RETRIES", "1")) if grounding() == "enforced" else 0)):
        req = LLMRequest(system=system, stage="customer_single", max_tokens=4000, messages=msgs, json_schema=SCHEMA, stable_prefix=len(system),
                         metadata={"ref": f"{sit.id}-{rec.method}-cust-{turn}" + ("-cut" if cut_prefix else "") + (f"-r{k}" if k else "")})
        r = await cust.client.complete(req)
        d = _json(r.text)
        if guard() == "integrity" and isinstance(d.get("chosen_act"), str) and d["chosen_act"] not in ACTS:
            d["chosen_act"] = "other"                    # the act menu offers names (affirm, deny) this schema never listed
        c = check(d, private=cust.state["private"], heard=heard, agent_played=agent_played, draw=draw, motivated=mot, first_turn=first)
        rec.responses.append({"role": "customer", "turn": turn, "text": r.text, "model": r.model, **({"rejected": c["hard"] + c["soft"]} if c["hard"] or c["soft"] else {})})
        form = speech_form(d["clean_speech"], d["spoken_latin"], may_switch_language(sit)) if (length_mode() == "heldout" or grounding() != "off") and not c["hard"] else []
        if form and k < MAX_RETRIES:                         # representation only: asked again, then kept and recorded
            rec.responses[-1]["rejected"] = form
            c = {"hard": form, "soft": c["soft"]}
        elif form:
            c["soft"] = c["soft"] + form
        miss = early_end(draw, d["chosen_act"], agent_played) or length_miss(d["clean_speech"], draw, d["chosen_act"])
        import os
        limit = int(os.environ.get("ZEN_LENGTH_RETRIES", "1"))
        if miss and not c["hard"] and draw.get("retried", 0) < limit:          # one retry, then kept and logged
            draw["retried"] = int(draw.get("retried", 0)) + 1; draw.setdefault("first_miss", miss)
            rec.responses[-1]["rejected"] = miss
            msgs = msgs + [Message(role="assistant", content=r.text or "{}"), Message(role="user", content="Say the same thing again but: " + "; ".join(miss) + ". Keep any value you were asked for. " + (f"Count them: clean_speech has at most {draw['length']['hi']} words, and spoken_latin says the same words. " if limit > 1 else "") + "Reply again with ONLY the JSON object.")]
            continue
        if draw.get("enforced"):
            draw["miss"] = miss
        if not c["hard"] and (not c["soft"] or k == MAX_RETRIES or guard() == "integrity"):
            break
        if k >= MAX_RETRIES:
            raise MalformedParticipantOutput(f"customer turn {turn}: {c['hard']}")
        msgs = msgs + [Message(role="assistant", content=r.text or "{}"), Message(role="user", content="Not acceptable: " + "; ".join(c["hard"] + c["soft"]) + ". Reply again with ONLY the corrected JSON object.")]
    known = {i.get("id") for i in sit.customer.intentions}
    act = d["intention"] if d.get("intention") in known and d["chosen_act"] != "silent" else None
    rec.requests.append({"role": "customer", "turn": turn, "stage": "customer_single", "system_sha256": _sha(system), "guidance": cust.guidance,
                         "framing": VERSION, "exemplar_sources": cust.exemplar_sources, "draws": draw, "retries": k, "cut_in": bool(cut_prefix), "soft_off_target": c["soft"] or None,
                         "spoken": d["clean_speech"].strip(), "chosen_act": d["chosen_act"], "disclosed_slots": d["disclosed_slots"], "intention_acted": act})
    if act:
        cust.acted.add(act)
    rec.customer_state.append({"turn": turn, **{k2: v for k2, v in cust.state.items() if k2 != "private"}})
    mode = {"silent": "silent", "hang_up": "hang_up"}.get(d["chosen_act"], "reply")
    return {"mode": mode, "utterance": d["clean_speech"].strip(), "spoken_latin": d["spoken_latin"].strip(), "chosen_act": d["chosen_act"], "draws": draw}
