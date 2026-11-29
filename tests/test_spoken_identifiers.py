"""Regressions found in fresh-hi-r3 (2026-11-22): validator false positives under transcript-format/1."""
from zen.validation.grounding import _ids
from zen.validation.spoken_numbers import spoken_values
from zen.validation.validators import visible_ids


def test_number_word_after_sau_adds():
    assert spoken_values("do hazaar teen sau ek")[0][0] == 2301
    assert spoken_values("paanch sau pachaas")[0][0] == 550


def test_sau_alone_and_separate_numbers_unchanged():
    assert spoken_values("teen sau")[0][0] == 300
    assert spoken_values("do hazaar ek")[0][0] == 2001


def test_identifier_spoken_as_letters_plus_number_words_is_grounded():
    assert "BK2301" in _ids("BK do hazaar teen sau ek waiting period")
    assert "BK2301" in _ids("BK 2301")


def test_identifier_seen_in_lowercased_tool_result_counts_as_visible():
    assert "id:cmp-3301" in visible_ids('{"complaint_id": "cmp-3301"}')
