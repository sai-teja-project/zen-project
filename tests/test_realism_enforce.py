import asyncio, re, types
import pytest
from zen.simulation import customer_single as CS, realism_enforce as RE

@pytest.mark.parametrize("a,b", [("09:00 बजे आइए", "नौ बजे आइए"), ("9 AM पर", "सुबह नौ बजे पर"), ("सुबह 9 बजे", "सुबह नौ बजे"), ("9:30 am", "सुबह साढ़े नौ बजे"), ("19:30", "शाम साढ़े सात बजे"), ("1:30 pm", "दोपहर डेढ़ बजे"), ("2:45 pm", "दोपहर पौने तीन बजे"),
    ("₹24,900 लगेंगे", "चौबीस हज़ार नौ सौ रुपये लगेंगे"), ("₹3,12,000", "तीन लाख बारह हज़ार रुपये"), ("UP32AB4721", "U P, तीन दो, A B, चार सात दो एक"), ("14 November को", "चौदह November को"), ("2026-11-14", "चौदह November"),
    ("BK-2301", "B K दो तीन शून्य एक"), ("8.5 %", "आठ point पाँच percent"), ("60 महीने", "साठ महीने"), ("ठीक है <end_call/>", "ठीक है <end_call/>")])
def test_speak(a, b): assert RE.speak(a) == b

def test_every_output_is_digit_free_and_idempotent():
    for t in ("₹1,05,500 और 12 बजे", "9876543210", "16.5 km, 2 दिन", "MH 12 EF 2210", "25%", "Rs. 500"):
        o = RE.speak(t); assert not re.search(r"\d", o) and RE.speak(o) == o, (t, o)

def test_values_survive():
    from zen.validation.spoken_numbers import spoken_values
    for n in (24900, 312000, 1500, 68, 125000): assert n in [int(v) for v, _ in spoken_values(RE.words(n))], n

def test_rewrite_trigger_and_readback_exemption():
    long = " ".join(["शब्द"] * 40)
    assert RE.needs_rewrite(long + "।") and not RE.needs_rewrite("छोटा वाक्य।")
    assert not RE.needs_rewrite(long + " चौबीस हज़ार रुपये, confirm कर दूँ?") and not RE.needs_rewrite(long + " चोट तो नहीं?")

def test_bad_rewrites_are_discarded():
    old = "आपका bill चौबीस हज़ार रुपये है और गाड़ी कल नहीं मिलेगी क्योंकि part नहीं आया <end_call/>"
    assert "numbers changed" in RE.rewrite_problems(old, "bill पच्चीस हज़ार रुपये, गाड़ी कल नहीं <end_call/>")
    assert "negation changed" in RE.rewrite_problems(old, "bill चौबीस हज़ार रुपये, गाड़ी कल <end_call/>")
    assert "end_call changed" in RE.rewrite_problems(old, "bill चौबीस हज़ार रुपये, कल नहीं")
    class C:
        async def complete(self, r): return types.SimpleNamespace(text="bill एक हज़ार", model="m")
    out, info = asyncio.run(RE.shorten(C(), old, "x")); assert out == old and not info["applied"]

def test_examples_have_real_lengths_and_no_digits():
    L = sorted(RE.n_words(x[2:]) for x in RE.EXAMPLES.splitlines() if x.startswith("- "))
    assert 15 <= len(L) <= 20 and max(L) <= 35 and not re.search(r"\d", RE.EXAMPLES.replace("2 दिन", ""))

def test_length_draw_matches_target_and_miss_is_detected(monkeypatch):
    monkeypatch.setenv("ZEN_GROUNDING", "enforced")
    D = [CS.draws(types.SimpleNamespace(id=f"S{i}", seed=1), 4) for i in range(3000)]
    assert .38 < sum(d["length"]["hi"] <= 3 for d in D) / 3000 < .44 and .01 < sum(d["asks"] for d in D) / 3000 < .03
    d = {"enforced": "x", "asks": False, "length": {"lo": 1, "hi": 3}}
    assert CS.length_miss("हाँ जी मैं आ जाऊँगा कल", d, "answer") and not CS.length_miss("हाँ जी", d, "answer") and CS.length_miss("कब आऊँ", d, "ask") and not CS.length_miss("", d, "silent")
    monkeypatch.setenv("ZEN_GROUNDING", "draws"); assert "enforced" not in CS.draws(types.SimpleNamespace(id="S", seed=1), 4)
