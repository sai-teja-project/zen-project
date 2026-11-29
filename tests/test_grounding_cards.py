import pytest
from zen.qa import production_grounding as P
from zen.simulation import customer_single as CS


@pytest.mark.parametrize("t", ["9876543210", "UP32EF2210", "BK-2301", "a@b.com", "house no 12", "Suresh ji", "Mr. Kumar", "गाड़ी खराब", "word " * 30, "226010"])
def test_cards_with_personal_patterns_are_rejected(t): assert P.reject({"reason": t})


def test_abstract_card_and_known_names():
    assert not P.reject({"reason": "asks how long the wait is", "share": 0.4, "tags": ["callback"]})
    assert P.reject({"reason": "asks for Suresh"}, {"suresh"})


def test_split_is_stable_and_ack():
    assert P.half("x") == P.half("x") and P.ACK.search("haan ji theek hai") and not P.ACK.search("haan gaadi kharab hai")


def test_distance_is_zero_for_same_and_positive_for_shift():
    assert P.distance(["a b", "c"], ["a b", "c"])["length_w1_words"] == 0 and P.distance(["a"] * 9, ["a b c d"] * 9)["length_w1_words"] == 3


def test_cards_change_only_the_flagged_mode(monkeypatch):
    import types
    s = types.SimpleNamespace(id="S", seed=1); monkeypatch.delenv("ZEN_GROUNDING", raising=False); a = CS.draws(s, 3); assert "phase" not in a
    monkeypatch.setenv("ZEN_GROUNDING", "cards"); assert CS.draws(s, 0)["phase"] == "opening" and CS.draws(s, 5, "धन्यवाद")["phase"] == "closing" and "%" in CS.card_text("middle")


def test_runtime_metadata_is_not_speech():
    m = [{"role": "user", "content": "call_info: {x: 1}"}, {"role": "user", "content": "haan ji"}, {"role": "assistant", "content": "ji"}]
    assert P.spoken(m) == ["haan ji"]
