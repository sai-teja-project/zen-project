"""correctness-1 step 4: known-answer tests for the false-positive causes found by replaying the stored adjudications (synthetic sentences in the patterns, no stored text)."""
import datetime, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src"))
from zen.engine.v2_gates import send_promise_clauses
from zen.engine import tool_integrity as TI


def test_offer_split_by_a_comma_is_not_a_send_promise():
    assert send_promise_clauses("मैं आपको WhatsApp पर कोटेशन भेज दूँ, ठीक रहेगा?") == []
    assert send_promise_clauses("Shall I send the quotation on WhatsApp, would that be okay?") == []
    assert send_promise_clauses("வாட்ஸ்அப்ல கோட்டேஷன் அனுப்பவா, சரியா?") == []


def test_real_send_promises_are_still_flagged():
    assert send_promise_clauses("मैं आपको WhatsApp पर कोटेशन भेज रही हूँ, ठीक है।")        # a promise, no offer form, ends with a full stop
    assert send_promise_clauses("I will send the quotation on WhatsApp now.")
    assert send_promise_clauses("मैं अभी WhatsApp पर भेज रही हूँ")


def test_relative_day_words_resolve_dates_helper_only():
    cd = datetime.date(2026, 11, 16)                                   # Monday
    assert 17 in TI._relative_days("kal subah aa jaiye", cd) and 18 in TI._relative_days("parso", cd) and 17 in TI._relative_days("நாளைக்கு", cd)
    assert 16 in TI._relative_days("आज ही", cd) and TI._relative_days("no day words", cd) == set()
    assert TI._relative_days("kal", None) == set()


def test_arg_agreement_accepts_a_weekday_when_the_prompt_has_no_date():
    ev = [{"id": "E1", "type": "stt_final", "text": "can you check Thursday"}, {"id": "E2", "type": "tool_call", "tool_name": "get_service_slots", "arguments": {"date": "2026-11-19", "workshop_id": "W"}}]
    st = {"context": {"now": "2026-11-16T13:00:00+05:30"}}
    assert TI.agreement_issues(ev, st, "") == []
    ev2 = [{"id": "E1", "type": "stt_final", "text": "can you check the 17 tarikh"}, ev[1]]
    assert TI.agreement_issues(ev2, st, "")                              # a real mismatch is still reported


def test_callback_offers_and_conditionals_are_not_promises_but_promises_are():
    from zen.engine.v2_gates import callback_promise_clauses
    assert callback_promise_clauses("मैं आपको कल कॉल बैक कर दूँ, ठीक रहेगा?") == []
    assert callback_promise_clauses("வேணும்னா நான் நாளைக்கு கால் பேக் பண்றேன்.") == []
    assert callback_promise_clauses("I will call you back tomorrow, okay?")               # a promise plus a tag question
    assert callback_promise_clauses("मैं आपको वापस call करूँगी।")


def test_roman_and_long_weekday_forms_resolve():
    cd = datetime.date(2026, 11, 16)
    assert 19 in TI._days("guruvaar ko dekhiye", cd) and 19 in TI._days("வியாழக்கிழமை வரலாமா", cd) and 21 in TI._days("shanivaar", cd)


def test_tag_question_after_a_promise_stays_a_promise_and_relative_days_do_not_hide_a_mismatch():
    assert send_promise_clauses("मैं WhatsApp पर भेज देती हूँ, ठीक है?")                    # bare tag question: still a promise
    ev = [{"id": "E1", "type": "stt_final", "text": "kal 19 tarikh"}, {"id": "E2", "type": "tool_call", "tool_name": "get_service_slots", "arguments": {"date": "2026-11-20", "workshop_id": "W"}}]
    assert TI.agreement_issues(ev, {"context": {"now": "2026-11-16T10:00:00+05:30"}}, "")      # dialogue said 19, call used 20: reported (relative words are not used to excuse it)


def test_language_en_flags_whole_english_caller_turns_in_a_tamil_call_only():
    from zen.evaluation.confirmation import language_of_turn
    flag = lambda t, lang="ta-IN": (lambda L: L["full_english"] and L["latin_words"] >= 6 and L["english_stop_share"] >= 0.3)(language_of_turn(t, lang))
    assert flag("Okay sir, what about the SX variant? How much more will it cost?")
    assert flag("Okay, actually I have a Swift, 2019 model. If I give that in exchange, how much will I get?")
    assert not flag("Hello, Creta price?")                                   # short, below the word floor
    assert not flag("ஆமா sir, SX variant price என்ன, EMI கூட சொல்லுங்க")        # Tamil script: never flagged
    assert not flag("EMI down payment on-road price booking")                # car words only: stop-word share below the floor
