"""question-mix/1 (analysis only): the kind a turn ENDS with. Synthetic strings only."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src"))
from zen.evaluation.question_mix import kind  # noqa: E402


def test_not_a_question():
    assert kind("Booking ho gayi hai.") is None and kind("") is None


def test_check_in_and_closers():
    assert kind("Aapka booking confirm hai. Kya main aur kuch madad kar sakti hoon?") == "check_in"
    assert kind("Can I help you with anything else?") == "check_in"           # not consent, although it contains "can I"
    assert kind("வேற ஏதாவது help வேணுமா?") == "check_in"
    assert kind("ठीक है?") == "check_in"


def test_readback_is_not_filler():
    assert kind("TN38EF2210, सही है?") == "missing_value"


def test_protected_kinds_unchanged_order():
    assert kind("Kya main quotation WhatsApp par bhej doon?") == "consent"
    assert kind("Aap safe jagah par hain?") == "safety"
    assert kind("Kya main Ramesh ji se baat kar rahi hoon?") == "identity"
    assert kind("SX chahiye ya SX(O)?") == "choice"


def test_missing_value_and_other():
    assert kind("Aapki gaadi ka registration number bataiye?") == "missing_value"
    assert kind("Service kab karwana chahenge?") == "missing_value"
    assert kind("Pichhli baar kya hua tha?") == "missing_value"           # question-mix/2: information request
    assert kind("அச்சச்சோ, அப்படியா?") == "other" and kind("अच्छा?") == "other" and kind("Hmm?") == "other"   # backchannels


def test_v2_romanised_and_yes_no_forms():
    assert kind("Aapki gaadi abhi chal rahi hai?") == "missing_value"
    assert kind("Car ஓடுதா?") == "missing_value"
    assert kind("Toh main aapka slot book kar doon?") == "consent"
    assert kind("Kuch aur poochna hai aapko?") == "check_in"
    assert kind("Samajh aaya sir?") == "check_in"
    assert kind("Payment ho gaya tha kya?") == "missing_value"


def test_v2_romanised_tamil():
    assert kind("Unga car service pannitingala?") == "missing_value"
    assert kind("Booking date theriyuma?") == "missing_value"
    assert kind("Neenga showroom-ku eppo vareenga?") == "missing_value"
    assert kind("Vera ethavathu venuma?") == "check_in"
    assert kind("Sari, appadiya?") == "other"
