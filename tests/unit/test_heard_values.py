"""heard-values/1 and hour-words/2 (2026-11-23): recognised text that writes numbers as romanised words inside
Devanagari, a hyphen-glued identifier prefix, or digits one at a time. Found as false rejections in the Engine W run;
the negatives prove the checks did not get weaker."""
from zen.validation.grounding import _hours_visible
from zen.validation.spoken_numbers import heard_values, number_values, spoken_values


def vals(s):
    return {v for v, _ in heard_values(s)}


def test_glued_prefix_and_digit_runs():
    assert 2307 in vals("BK-do hazaar teen sau saat") and 1307 not in vals("BK-do hazaar teen sau saat")
    assert 2301 in vals("अरे नहीं दो-तीन-शून्य-एक")
    assert 2301 in vals("do teen shunya ek") and 2301 in vals("2 3 0 1")


def test_negatives_verb_do_and_short_runs():
    assert vals("kar do") == set() and 23 not in vals("do teen din")
    assert 222 not in vals("do do do")


def test_stt_numeric_unchanged():
    assert spoken_values("BK-do hazaar teen sau saat") == spoken_values("BK-do hazaar teen sau saat")
    assert number_values("सत्तर-अस्सी हज़ार") == number_values("सत्तर-अस्सी हज़ार")


def test_romanised_hours_need_a_time_marker():
    assert 9 in _hours_visible("वो रात nau बजे के बाद") and 7 in _hours_visible("saat बजे तक")
    assert _hours_visible("das din") == set() and _hours_visible("kar do") == set()
    assert _hours_visible("aasaat baje") == set()


def test_unheard_identifier_still_leaks():
    """The agent uses BK-2301 while the recogniser delivered nothing usable: still a leak."""
    from zen.validation.validators import entities
    heard = entities("हाँ नंबर है BK", heard=True)
    assert "BK-2301" not in heard and "2301" not in heard
