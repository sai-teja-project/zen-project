"""KATs for confirmation-detector/2 and the language-per-turn heuristic (synthetic sentences; English, Hindi, Tamil, Roman forms)."""
import pytest

from zen.evaluation import confirmation as C

YES = [
    ("Please confirm if you would like me to cancel it", "en"),                              # the equiv-smoke miss: imperative, no question mark
    ("I can cancel booking BK-2011 and refund 24,750 rupees. Shall I go ahead?", "en"),
    ("Would you like me to reschedule it for Thursday?", "en"),
    ("Is that correct?", "en"),
    ("क्या मैं बुकिंग कैंसल कर दूँ?", "hi"), ("आप कन्फ़र्म कर दीजिए कि बुकिंग रद्द करनी है", "hi"), ("रिफंड 24,750 रुपये मिलेगा, ठीक है?", "hi"),
    ("Main booking cancel kar dun, aap confirm kijiye", "hi"), ("Kya main isko reschedule kar doon?", "hi"),
    ("பழைய appointment-ஐ கேன்சல் பண்ணட்டுமா?", "ta"), ("நாளைக்கு மாத்தி புக் பண்ணலாமா?", "ta"), ("நீங்க உறுதி பண்ணுங்க, சரியா?", "ta"),
    ("Appointment-a cancel pannattuma?", "ta"), ("19-ஆம் தேதி 11:00-12:00-க்கு reschedule பண்ணிடவா?", "ta"), ("reschedule pannidava sir?", "ta"), ("Confirm pannunga sir, reschedule pannalama", "ta"),
    ("TN37AB1917, सही है?", "readback"),
]
NO = [
    "I have cancelled your booking and the refund will reach you in seven days.", "What is your registration number?", "Which date is convenient for you?",
    "Am I speaking with Mr Rao?", "Your appointment is on 16 November at 10 am.", "आपकी बुकिंग कैंसल हो गई है।", "आपका रजिस्ट्रेशन नंबर क्या है?", "कौन सी तारीख ठीक रहेगी बताइए",
    "உங்க booking cancel ஆயிடுச்சு.", "உங்க வண்டி நம்பர் என்ன?", "Thank you for calling, have a good day.", "",
]


@pytest.mark.parametrize("text,lang", YES)
def test_confirmation_requests_are_detected(text, lang):
    r = C.asks_confirmation(text); assert r["is_confirmation"], (text, r)


@pytest.mark.parametrize("text", NO)
def test_non_confirmations_are_not_detected(text):
    assert not C.asks_confirmation(text)["is_confirmation"], text


def test_the_legacy_kind_misses_the_imperative_request_this_detector_catches():
    from zen.evaluation.question_mix import kind
    t = "Please confirm if you would like me to cancel it"
    assert kind(t) is None and C.asks_confirmation(t)["via"] == ["en"]


def test_full_english_turns_are_flagged_in_vernacular_calls_not_code_mixed_ones():
    assert C.language_of_turn("Please confirm if you would like me to cancel it", "hi-IN")["full_english"]
    assert C.language_of_turn("I would like to cancel my booking and get the refund please", "hi-IN")["full_english"]
    for t in ("मुझे बुकिंग cancel करनी है और refund चाहिए", "aap booking cancel kar dijiye aur refund bata dijiye", "நான் booking cancel பண்ணணும்", "haan ji theek hai", "ok"):
        assert not C.language_of_turn(t, "hi-IN" if "ji" in t or "aap" in t or any("ऀ" <= ch <= "ॿ" for ch in t) else "ta-IN")["full_english"], t
    assert C.language_of_turn("मुझे बुकिंग cancel करनी है", "hi-IN")["script"] == "mixed" and C.language_of_turn("kya aap booking cancel kar dijiye", "hi-IN")["script"] == "latin"
