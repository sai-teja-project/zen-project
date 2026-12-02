"""Amendment 26 (beat-verify/3): an stt_confusion beat is done only when the channel APPLIED the corruption to the recognised text.
Cases: Tamil baseline (screen-s2-baseline P2602-003) and wave 1 (screen-s2-wave1 P2602-003): the beat was armed at customer turn 4 and marked done,
but planted_applied was empty. Structural facts only (no conversation text)."""
import asyncio

from zen.engine.v3 import Channel, verify

TAMIL_BEAT = {"k": 3, "kind": "stt_confusion", "plant": "stt_confusion:registration", "slot": None, "value": None, "done": False}   # value None, as stored
PRE = {"stt_confusion:registration": {"slot": "registration", "clean": "TN37AB1917", "heard": "TN37AB1970"}}


def _realise(utterance: str, armed: bool = True):
    side: dict = {}
    ch = Channel("ta-IN", [], PRE, [], side)
    if armed: ch.armed = "stt_confusion:registration"
    heard, note = asyncio.run(ch.realise(utterance, "ta-IN", [], "voice"))
    return ch, side, heard


def test_valueless_beat_is_not_verified_by_digits_in_the_callers_line():
    """the stored bug: value None + any digit in the line marked the beat done"""
    assert not verify(TAMIL_BEAT, "முப்பத்தேழு 1917 இல்லை 37 ok", [], 0)
    assert not verify(TAMIL_BEAT, "no digits at all", [], 0)


def test_beat_is_verified_only_when_applied():
    assert verify(TAMIL_BEAT, "anything", [], 0, applied=True)
    assert not verify(TAMIL_BEAT, "anything", [], 0, applied=False)
    assert not verify({**TAMIL_BEAT, "value": "TN37AB1917"}, "TN37AB1917", [], 0)       # the value in the line is intent, not application


def test_channel_applies_only_on_a_literal_match_and_records_it():
    ch, side, heard = _realise("my number is TN37AB1917")
    assert "TN37AB1970" in heard and side["planted_applied"][0]["condition"] == "stt_confusion:registration"
    assert side["planted_applied"][0]["customer_turn"] == ch.turn == 1
    assert side["code_confusions"][0]["corrupt"] == "TN37AB1970"


def test_channel_does_not_apply_when_the_value_is_not_in_the_line_and_stays_armed():
    ch, side, heard = _realise("it is the same one as before")
    assert "planted_applied" not in side and "code_confusions" not in side
    assert ch.armed == "stt_confusion:registration"           # still armed; the beat stays pending and is reported unrealised if never applied


def test_unarmed_channel_never_applies():
    _, side, _ = _realise("my number is TN37AB1917", armed=False)
    assert "planted_applied" not in side
