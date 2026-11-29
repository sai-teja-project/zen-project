"""realism-control/1 (2026-11-23): deterministic triggers and guards; the model revision itself is evaluated offline."""
import asyncio
import types

from zen.evaluation.turn_function import classify
from zen.simulation import realism_control as RC


def test_turn_functions():
    assert classify("जी", False, False) == "acknowledgement"
    assert classify("क्या मैं booking cancel कर दूँ?", False, False) == "consent"
    assert classify("ठीक है, धन्यवाद।", False, True) == "closing"
    assert classify("Loan के 13,00,000 आ चुके हैं।", True, False) == "tool_result"


def test_triggers_are_function_aware_and_there_is_no_universal_cap():
    long_consent = "जी, 10,79,000 के loan पर 60 महीने की EMI करीब 22,451 आएगी, ये indicative है। क्या मैं quotation भेज दूँ?"
    assert "avoidable_question" not in RC.triggers(long_consent, "consent", "", [])            # consent must ask
    assert "avoidable_question" in RC.triggers("जी, quotation भेज दिया है। कुछ और पूछना है?", "tool_result", "", [])
    assert RC.triggers("जी", "acknowledgement", "", []) == []
    assert "premature_close" in RC.triggers("धन्यवाद, आपका दिन शुभ हो।", "closing", "aur EMI kitni banegi?", [])


def test_guard_blocks_lost_values_qualifiers_and_needed_questions():
    o = "Swift का indicative value 2,87,000 है, inspection के बाद final होगा।"
    assert RC.guard(o, "Swift का value 2,87,000 है।", "multi_part")                         # lost qualifiers
    assert RC.guard(o, "Swift का indicative value 2,80,000 है, inspection के बाद final होगा।", "multi_part")
    assert RC.guard("कौन सा ठीक रहेगा, 18 या 19?", "ठीक है।", "clarification")
    assert RC.guard("SX का 16,91,000 है, offer भी है। कुछ और?", "SX का 16,91,000 है, offer भी है।", "tool_result") == []


def test_no_trigger_means_no_model_call():
    class Boom:
        async def complete(self, req):
            raise AssertionError("must not be called")
    out, rec = asyncio.run(RC.control("जी", function="acknowledgement", customer_last="", earlier_agent=[], client=Boom()))
    assert out == "जी" and rec["decision"] == "no_trigger"


def test_a_failed_guard_keeps_the_original():
    class R:
        async def complete(self, req):
            return types.SimpleNamespace(text='{"decision": "revise", "text": "Pads लगेंगे।", "changes": []}', model="x")
    o = "Front brake pads के 2,800 लगेंगे, total 21,300 बनेगा। क्या pads करवा दें? और कुछ?"
    out, rec = asyncio.run(RC.control(o, function="multi_part", customer_last="total?", earlier_agent=[], client=R()))
    assert out == o and rec["decision"] == "kept (guard failed)"
