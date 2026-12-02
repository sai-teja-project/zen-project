"""KATs for caller-drift-guard/2. All lines are invented for the test (no run or production text)."""
import pytest
from pathlib import Path

from zen.engine import caller_guard as G

ASK = ["अपना registration number बताइए?", "உங்க booking ID சொல்லுங்க?", "Please tell me your mobile number.", "आपका नंबर क्या है?"]


@pytest.mark.parametrize("agent", ASK)
def test_a_value_request_ignored_is_redone(agent):
    assert G.must_answer_first(agent, "हाँ जी ठीक है")


@pytest.mark.parametrize("reply", [
    "MH12 AB 4521 है", "नौ आठ सात छह", "ஒண்ணு ரெண்டு மூணு நாலு",          # gives the value, in digits or words
    "कौन सा नंबर?", "எந்த நம்பர் கேக்குறீங்க",                                  # clarification is correct behaviour
    "एक मिनट रुकिए", "ஒரு நிமிஷம் பாக்கறேன்", "मुझे याद नहीं",                    # holds or declines, as people do
])
def test_an_answer_a_question_or_a_hold_is_kept(reply):
    assert not G.must_answer_first("अपना registration number बताइए?", reply)


@pytest.mark.parametrize("agent,reply", [
    ("आपकी booking कल सुबह की है, ठीक रहेगा?", "हाँ ठीक है"),                      # v1 fired on the word booking
    ("बताइए, मैं कैसे help करूँ?", "service करवानी थी"),                            # v1 fired on बताइए
    ("எந்த நாள் வசதி, சொல்லுங்க?", "வியாழக்கிழமை"),                              # a request, but not for a number or id
    ("आपका registration number वही है ना?", "हाँ वही है"),                          # a confirmation, answered yes
    ("मैं booking cancel कर दूँ?", "नहीं रहने दीजिए"),
    ("आपका नंबर मिल गया। बताइए और कुछ?", "बस इतना ही"),                            # noun and request in different sentences
])
def test_ordinary_replies_are_not_redone(agent, reply):
    assert not G.must_answer_first(agent, reply)


def test_no_agent_line_never_fires_and_engine_uses_this_guard():
    assert not G.must_answer_first(None, "हाँ")
    from pathlib import Path
    v3 = (Path(__file__).resolve().parents[2] / "src/zen/engine/v3.py").read_text()
    assert "must_answer_first(agent_line, utt)" in v3 and "ASKS_FACT" not in v3


# ---- owner 2026-12-01: prove the narrowed rule still FIRES on genuine violations and is silent on the old false positives -------------
GENUINE = [   # a request for a number or id, answered with something that is none of: the value, a question, a hold or a refusal (invented lines)
    ("आपका registration number बताइए?", "मेरी गाड़ी कल से स्टार्ट नहीं हो रही"),         # raises its own grievance instead
    ("உங்க வண்டி எண் சொல்லுங்க?", "ரொம்ப நேரமா வெயிட் பண்றேன் இன்னும் யாரும் வரல"),      # complains instead of answering
    ("Could you share your booking ID?", "I called yesterday also and nothing happened"),
    ("आपका मोबाइल नंबर क्या है?", "ठीक है जी"),                                            # an acknowledgement is not the value
    ("உங்க job card ஐடி என்ன?", "சரிங்க"),
    ("Please tell me the registration number of the car.", "okay"),
    ("बुकिंग आईडी बताइए?", "वो तो सर्विस सेंटर वाले ने कहा था कि वो खुद देख लेंगे"),         # deflects without holding or declining
]


@pytest.mark.parametrize("agent,reply", GENUINE)
def test_genuine_violations_still_fire(agent, reply):
    assert G.must_answer_first(agent, reply)


@pytest.mark.parametrize("agent,reply", GENUINE)
def test_the_same_requests_are_silent_once_answered(agent, reply):
    for ans in ("MH12 AB 4521", "9 8 7 6 5 4 3 2 1 0", "नौ आठ सात छह पांच", "ஒண்ணு ரெண்டு மூணு நாலு"):
        assert not G.must_answer_first(agent, ans)


STORED = Path.home() / "zen_experiments/gold-t5/live/events.jsonl"


def _stored_turns():
    import json
    ev = [json.loads(l) for l in STORED.read_text().splitlines() if l.strip()]
    retried = {(e["call_id"], e.get("turn")): e["payload"] for e in ev if e.get("type") == "retry" and (e.get("payload") or {}).get("who") == "caller" and "first" in e["payload"]}
    last, rows = {}, []
    for e in ev:
        t, c, p = e.get("type"), e.get("call_id"), e.get("payload") or {}
        if t == "agent_said": last[c] = p.get("text") or ""
        if t == "caller_said":
            r = retried.get((c, e.get("turn"))); rows.append((last.get(c), r["first"] if r else p.get("text") or "", bool(r and str(r.get("reason", "")).startswith("Answer the agent"))))
    return rows


@pytest.mark.skipif(not STORED.exists(), reason="stored GOLD-T5 events not present")
def test_silent_on_every_stored_false_positive_and_not_disabled_by_accident():
    rows = _stored_turns()
    old = [(a, u) for a, u, was in rows if was]
    assert len(old) == 17                                                   # the 17 GOLD-T5 rejections ('answer the question first')
    assert not any(G.must_answer_first(a, u) for a, u in old)             # silent on all of them (15 had no value noun at all)
    lines = [a for a, _, _ in rows if a and G.asks_for_value(a)]
    assert lines, "no stored agent line asks for a value: the guard could never be exercised"
    for a in lines:                                                        # the real agent value-requests, answered with a non-answer: must fire
        assert G.must_answer_first(a, "हाँ ठीक है") and G.must_answer_first(a, "சரிங்க")


def test_value_request_phrasings_are_recognised_across_languages():
    asks = ["आपका registration number बताइए", "अपना नंबर बता दीजिए", "booking ID बताएं", "உங்க நம்பர் சொல்லுங்க", "உங்க எண் என்ன",
            "What is your registration number", "Please share the booking id", "Tell me your mobile number", "आपका आईडी क्या है", "ரெஜிஸ்ட்ரேஷன் நம்பர் சொல்லுங்க"]
    assert [a for a in asks if not G.asks_for_value(a)] == []
