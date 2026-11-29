import random

from zen.simulation.realization import split_pace, comprehension, comprehension_note
from zen.simulation.transcript_format import production_format
from zen.validation.spoken_numbers import spoken_values


def test_pace_line_is_never_spoken_and_agenda_parsed():
    spoken, pace = split_pace("<pace>now: EMI figure; later: insurance add-on, accessories</pace> जी, EMI लगभग 21 हज़ार बनेगी।")
    assert "<pace>" not in spoken and spoken.startswith("जी") and pace["later"] == ["insurance add-on", "accessories"]
    spoken, pace = split_pace("सीधा जवाब")
    assert spoken == "सीधा जवाब" and pace is None


def test_comprehension_is_causal_short_quiet_turn_rarely_partial():
    short = comprehension("जी बताइए", {"background": "quiet room", "noise": "none"}, random.Random(1))
    long = comprehension(" ".join(["शब्द"] * 60) + " 12000 15000 18000", {"background": "children at home", "noise": "intermittent"}, random.Random(1))
    assert short["p_partial"] < 0.05 and long["p_partial"] > 0.5 and "long turn" in long["causes"]
    assert comprehension_note("x", {**short, "partial": False}) == ""


def test_transcript_format_keeps_numbers_readable_by_validators():
    t = production_format("हाँ, budget 22,000 तक है?", "hi-IN")
    assert "?" not in t and "," not in t and 22000 in [v for v, _ in spoken_values(t)]


def test_formatted_year_is_still_grounded():
    t = production_format("मेरी गाड़ी 2019 की है", "hi-IN")
    assert 2019 in [v for v, _ in spoken_values(t)] and 2 not in [v for v, _ in spoken_values("paisa do na")]


def test_derived_product_and_interest_are_not_leaks():
    from zen.validation.validators import _derivable
    known = {"19503", "72", "1079000"}
    assert _derivable("1404216", known) and _derivable("325216", known) and not _derivable("1500000", known)
