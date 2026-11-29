from zen.simulation.dialogue_acts import classify_agent_turn
from zen.validation.spoken_numbers import spoken_values


def test_number_words_all_target_languages():
    for text, val in [("இரண்டு லட்சம் ரூபாய்", 200000), ("మూడు వేలు", 3000), ("ಐದು ಸಾವಿರ", 5000), ("അഞ്ച് ലക്ഷം", 500000), ("पाच हजार", 5000)]:
        assert val in [v for v, _ in spoken_values(text)], text


def test_rupee_unit_tagging_tamil():
    assert ("rupees" in [u for _, u in spoken_values("இரண்டு லட்சம் ரூபாய்")])


def test_act_classifier_slot_and_confirm_non_hindi():
    assert classify_agent_turn("உங்கள் வண்டி எந்த மாடல்?", 3) == "slot_question"
    assert classify_agent_turn("ಬುಕಿಂಗ್ ನಾಳೆ ಬೆಳಿಗ್ಗೆ ಹತ್ತು ಗಂಟೆಗೆ, ಸರಿನಾ?", 3) == "confirmation_request"
    assert classify_agent_turn("നന്ദി, നല്ല ദിവസം", 5) == "closing"
