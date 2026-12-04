"""correctness-1 attempt-2 fixes (owner 2026-12-04): KATs for the closing-question gate, the clock-time promise rule and the caller statement-repeat check.
Synthetic sentences in the patterns of the four attempt-2 failures (P2801-008 repeated 'anything else?', P2801-006 a promised time that is the clock reading, P2801-001 a repeated
complaint); the stored calls are replayed in scripts/c1_failure_replay.py."""
import sys, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src"))
from zen.engine import correctness1 as C1
from zen.engine import v3_turn_gates as PT


# ---- closing question (P2801-008)
def test_anything_else_detected_in_hi_ta_en():
    assert C1.anything_else_question("ठीक है, मैंने बुकिंग कर दी है। और कुछ मदद चाहिए?")
    assert C1.anything_else_question("बुकிங் ஆச்சு. வேறு ஏதாவது உதவி வேணுமா?")
    assert C1.anything_else_question("Is there anything else I can help you with?")
    assert not C1.anything_else_question("आपकी बुकिंग कन्फर्म है, कुछ और नहीं करना है।")      # a statement, not a question
    assert not C1.anything_else_question("आप किस तारीख को आना चाहेंगे?")


def test_first_ask_after_goal_is_allowed_second_ask_and_early_ask_are_not():
    q = "बुकिंग हो गई है। और कुछ मदद चाहिए?"
    assert C1.closing_question_issues([], q, goal_done=True) == []
    assert C1.closing_question_issues(["ठीक है।", q], "और कुछ चाहिए आपको?", goal_done=True)           # asked before: repeated
    assert C1.closing_question_issues(["अभी तारीख बताइए।"], q, goal_done=False)                     # goal not done: premature
    assert C1.closing_question_issues([q], "धन्यवाद, आपका दिन शुभ हो।", goal_done=True) == []        # a closing line is never blocked


def test_early_close_note_never_asks_again_after_decline():
    assert C1.close_blocked_note(asked_else=True, goal_done=True) is None                            # close stands
    n = C1.close_blocked_note(asked_else=False, goal_done=True)
    assert n and "once" in n[0] and "do not end" not in n[0].replace("do not close", "")
    n2 = C1.close_blocked_note(asked_else=False, goal_done=False)
    assert n2 and "anything else" not in n2[0]


def test_finish_rule_text_states_pending_request_and_once_only():
    t = C1.call_handling("hi-IN")
    assert "no pending request or open question" in t and "at most once in the whole call" in t and "never ask it again" in t and "<end_call/>" in t


# ---- promised clock time (P2801-006)
STATE = {"now": "2026-11-16T11:15:00+05:30", "customer": {"name": "X"}}
PROMPT = "## Call context\n- Current date and time: 2026-11-16T11:15:00+05:30 (Monday).\nFollow-up SLA: 24 hours."


def _ev(agent_text, extra=()):
    return [*extra, {"id": "E9", "type": "agent_generated", "raw_text": agent_text}]


def test_promised_time_equal_to_the_clock_reading_is_flagged():
    for txt in ("मैं कल सुबह 11:15 तक आपको अपडेट दे दूँगी।", "I will update you by 11:15 tomorrow morning.", "நாளைக்கு 11:15 க்குள்ள அப்டேட் தரேன்."):
        assert PT.clock_time_issues(_ev(txt), STATE, PROMPT), txt


def test_time_from_a_tool_result_the_caller_or_without_a_future_cue_is_not_flagged():
    res = {"id": "E5", "type": "tool_result", "tool_name": "get_service_slots", "result": {"slots": ["2026-11-17T11:15", "12:00"]}}
    assert PT.clock_time_issues(_ev("कल 11:15 का स्लॉट खाली है।", [res]), STATE, PROMPT) == []                 # returned by a tool
    said = {"id": "E4", "type": "stt_final", "text": "मुझे कल 10:30 बजे आना है"}
    assert PT.clock_time_issues(_ev("ठीक है, कल 10:30 बजे का नोट कर लिया।", [said]), STATE, PROMPT) == []       # the caller's own time
    assert PT.clock_time_issues(_ev("अभी 11:15 बजे हैं, और आपका केस खुला हुआ है।"), STATE, PROMPT) == []          # the current time, no future cue
    assert PT.clock_time_issues(_ev("क्या मैं कल 11:15 पर कॉल करूँ?"), STATE, PROMPT) == []                       # a question, not a promise


def test_gold_turn_issues_only_adds_the_clock_rule_under_c1():
    ev = _ev("I will update you by 11:15 tomorrow morning.")
    assert "unreturned_outcome" not in PT.gold_turn_issues(ev, STATE, PROMPT)                 # control profile unchanged
    assert "unreturned_outcome" in PT.gold_turn_issues(ev, STATE, PROMPT, c1=True)


# ---- caller statement repeat (P2801-001)
H = [("you", "मेरी गाड़ी की सर्विस का कॉलबैक कल आना था लेकिन अब तक कोई कॉलबैक नहीं आया"), ("agent", "मैं आपका केस देख रही हूँ, एक मिनट रुकिए।"), ("you", "ठीक है।"), ("agent", "आपके नंबर पर दर्ज है।")]


def test_repeated_complaint_is_flagged_new_information_is_not():
    assert PT.caller_statement_repeat_issues("मेरी गाड़ी की सर्विस का कॉलबैक कल आना था लेकिन कोई कॉलबैक अब तक नहीं आया है", H)
    assert PT.caller_statement_repeat_issues("मेरी गाड़ी का कॉलबैक कल आना था अब तक कोई कॉलबैक नहीं आया 3 दिन हो गए", H) == []
    assert PT.caller_statement_repeat_issues("ठीक है, तो मुझे कब तक बताएंगे आप", H) == []
    assert PT.caller_statement_repeat_issues("मेरी गाड़ी की सर्विस का कॉलबैक कल आना था लेकिन कोई कॉलबैक नहीं आया", [H[0]]) == []   # the agent has not answered in between


def test_twelve_hour_speech_of_a_returned_24_hour_time_is_not_flagged():
    res = {"id": "E5", "type": "tool_result", "tool_name": "get_service_slots", "result": {"slots": ["2026-11-17T18:30"]}}
    assert PT.clock_time_issues(_ev("कल शाम 6:30 तक आपका स्लॉट रखा है।", [res]), STATE, PROMPT) == []
    assert PT.clock_time_issues(_ev("कल शाम 7:45 तक आपका स्लॉट रखा है।", [res]), STATE, PROMPT)             # a time no tool returned
