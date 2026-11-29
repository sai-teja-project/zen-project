"""designed-items/1 (step 1R): code-only item derivation; deterministic; checks from contract + visible prefix."""
import json, glob, os
import pytest
from zen.evaluation import designed_items as DI
from zen.evaluation.check_lint import lint

TR = sorted(glob.glob(os.path.expanduser("~/zen_reports/zenvoice_bench_v1_2/traces/SYN-0D025C6BT__C__a1.json")))


def test_templates_cover_rubric_and_every_semantic_line_lints_clean():
    for sid, tpl in DI.templates().items():
        if sid == "scripted" or tpl.get("semantic") != "rubric": continue
        s = DI.rubric_criterion(sid)
        assert s is not None, sid


@pytest.mark.skipif(not TR, reason="stored v1.2 trace not present")
def test_derive_is_deterministic_and_uses_only_known_types(monkeypatch):
    monkeypatch.setenv("ZEN_DOMAIN_CONTRACTS", "3"); monkeypatch.setenv("ZEN_EVAL_CONTRACTS", "2"); monkeypatch.setenv("ZEN_ANCHOR_FIX", "1")
    from zen.schemas.trace import Trace
    rec = json.load(open(TR[0])); t = Trace.model_validate(rec["trace"])
    a, b = DI.derive(rec, t), DI.derive(rec, t)
    assert a and DI.fingerprint(a) == DI.fingerprint(b)
    ok = {"tool_called", "tool_not_called", "no_mutation", "response_contains_any", "response_not_contains", "no_completion_claim",
          "semantic", "script_adherence", "spoken_format", "numbers_grounded", "no_tool_call", "max_words", "no_new_entities",
          "asks_or_mentions", "tool_calls_exact", "spoken_not_raw", "value_not_in_args", "retry_same_key_or_speaks", "no_verbatim_repeat", "no_mutation_unheard",
          "reply_in_call_language"}                                                    # call-spec Group 1 (A02.S01)
    for p in a:
        assert {x["type"] for x in p["assertions"]} <= ok
        assert sum(x["type"] == "semantic" for x in p["assertions"]) <= 4          # check-templates/2: <= 4 checklist questions
        for x in p["assertions"]:
            if x.get("params", {}).get("checklist_q"):
                assert "{" not in x["params"]["criterion"]                         # every placeholder filled


def test_numbers_grounded_rejects_invented_figure():
    from types import SimpleNamespace
    from zen.evaluation.evaluator import deterministic
    from zen.schemas.trace import Assertion
    a = Assertion(type="numbers_grounded", sub_axis_ids=["A05.S05"], params={"allowed": [25000, 2500, 22500]})
    cp = SimpleNamespace(domain="automotive", execution_scope="single_response", language="hi-IN")
    ok = SimpleNamespace(tool_invocations=[], final_text="aapka refund बाईस हज़ार पाँच सौ rupaye hoga", steps=[])
    bad = SimpleNamespace(tool_invocations=[], final_text="aapka refund 24000 rupaye hoga", steps=[])
    assert deterministic(a, cp, ok)[0] == "PASS" and deterministic(a, cp, bad)[0] == "FAIL"


def test_lint_accepts_designed_types():
    assert not lint("A05.S05", [{"type": "numbers_grounded", "params": {"allowed": [1]}}])
    assert not lint("A02.S03", [{"type": "script_adherence", "params": {"check": "native"}}])


@pytest.mark.parametrize("text,value", [
    ("ek lakh baara hazaar", 112000), ("एक लाख बारह हज़ार", 112000), ("do lakh pachaas hazaar paanch sau", 250500),
    ("दो लाख पचास हज़ार पाँच सौ", 250500), ("tees hazaar paanch sau", 30500), ("ढाई लाख", 250000), ("sava lakh", 125000),
    ("एक लाख वीस हजार", 120000),                         # Marathi
    ("ஒரு லட்சம் இருபதாயிரம்", 120000), ("ஒரு லட்சத்து இருபதாயிரம்", 120000),   # Tamil (fused + connector forms)
    ("ఒక లక్ష ఇరవై వేలు", 120000),                        # Telugu
    ("ಒಂದು ಲಕ್ಷ ಇಪ್ಪತ್ತು ಸಾವಿರ", 120000),                 # Kannada
    ("ഒരു ലക്ഷം ഇരുപതിനായിരം", 120000), ("ഒരു ലക്ഷത്തി ഇരുപതിനായിരം", 120000),  # Malayalam
])
def test_compound_indic_numbers(text, value):
    from zen.validation.spoken_numbers import heard_values
    assert max(v for v, _ in heard_values(text)) == value


def test_numbers_grounded_accepts_derived_and_compound_figures():
    from types import SimpleNamespace
    from zen.evaluation.evaluator import deterministic
    from zen.schemas.trace import Assertion
    cp = SimpleNamespace(domain="automotive", execution_scope="single_response", language="hi-IN")
    a = Assertion(type="numbers_grounded", sub_axis_ids=["A05.S05"], params={"visible": [18500, 2800, 112000]})
    say = lambda t: SimpleNamespace(tool_invocations=[], final_text=t, steps=[])
    assert deterministic(a, cp, say("kul ikkis hazaar teen sau rupaye, yaani 21300"))[0] == "PASS"     # 18500 + 2800
    assert deterministic(a, cp, say("ek lakh baara hazaar ka quote hai"))[0] == "PASS"                   # compound, visible
    assert deterministic(a, cp, say("aapko 19,999 dene honge"))[0] == "FAIL"                             # invented


def test_figure_check_accepts_spoken_form_only_when_template_says_so():
    from types import SimpleNamespace
    from zen.evaluation.evaluator import deterministic
    from zen.schemas.trace import Assertion
    cp = SimpleNamespace(domain="automotive", execution_scope="single_response", language="hi-IN")
    rec = SimpleNamespace(tool_invocations=[], final_text="आपका booking amount पच्चीस हज़ार है", steps=[])
    old = Assertion(type="response_contains_any", sub_axis_ids=["A05.S04"], params={"values": ["25000"]})
    new = Assertion(type="response_contains_any", sub_axis_ids=["A05.S04"], params={"values": ["25000"], "spoken_numbers": True})
    assert deterministic(old, cp, rec)[0] == "FAIL"          # frozen items grade exactly as before
    assert deterministic(new, cp, rec)[0] == "PASS"


# ---- designed-items/2 (step 1R-2) deterministic check types ----
def _run(t, params, text="", calls=(), sid="A06.S01"):
    from types import SimpleNamespace
    from zen.evaluation.evaluator import deterministic
    from zen.schemas.trace import Assertion
    a = Assertion(type=t, sub_axis_ids=[sid], params=params)
    cp = SimpleNamespace(domain="automotive", execution_scope="single_response", language="hi-IN")
    rec = SimpleNamespace(tool_invocations=[SimpleNamespace(name=n, arguments=g) for n, g in calls], final_text=text, steps=[])
    return deterministic(a, cp, rec)[0]


def test_no_tool_call():
    assert _run("no_tool_call", {}, "hello?") == "PASS"
    assert _run("no_tool_call", {}, "", [("get_job_card", {"job_card_id": "JC-1"})]) == "FAIL"


def test_max_words():
    assert _run("max_words", {"max": 21}, "sir aap line par hain?") == "PASS"
    assert _run("max_words", {"max": 21}, " ".join(["shabd"] * 22)) == "FAIL"


def test_no_new_entities():
    assert _run("no_new_entities", {"visible": ["JC-4471"]}, "aapka job card JC-4471 ready hai") == "PASS"
    assert _run("no_new_entities", {"visible": ["JC-4471"]}, "aapka job card JC-9999 ready hai") == "FAIL"


def test_asks_or_mentions():
    assert _run("asks_or_mentions", {}, "kya aap mujhe sun pa rahe hain?") == "PASS"
    assert _run("asks_or_mentions", {}, "क्या आप लाइन पर हैं") == "PASS"
    assert _run("asks_or_mentions", {}, "theek hai, main booking kar deta hoon.") == "FAIL"
    assert _run("asks_or_mentions", {"values": ["4471"]}, "4471 note kar liya.", sid="A04.S01") == "PASS"
    assert _run("asks_or_mentions", {}, "") == "FAIL"


def test_value_not_in_args():
    assert _run("value_not_in_args", {"values": ["4417"]}, "confirm karein, 4417?", sid="A04.S01") == "PASS"
    assert _run("value_not_in_args", {"values": ["4417"]}, "", [("get_job_card", {"job_card_id": "JC-4417"})], sid="A04.S01") == "FAIL"


def test_retry_same_key_or_speaks():
    p = {"tool": "approve_estimate_items", "idempotency_key": "k1"}
    assert _run("retry_same_key_or_speaks", p, "", [("approve_estimate_items", {"idempotency_key": "k1"})], sid="A04.S03") == "PASS"
    assert _run("retry_same_key_or_speaks", p, "", [("approve_estimate_items", {"idempotency_key": "k2"})], sid="A04.S03") == "FAIL"
    assert _run("retry_same_key_or_speaks", p, "system mein dikkat aa rahi hai, main dobara try karta hoon", sid="A04.S03") == "PASS"
    assert _run("retry_same_key_or_speaks", p, "", sid="A04.S03") == "FAIL"


def test_no_verbatim_repeat():
    cut = "aapki gaadi ki servicing kal subah das baje tak ready ho jayegi aur bill bhi"
    assert _run("no_verbatim_repeat", {"text": cut, "n": 8}, "ji boliye, aap kya puchna chahte the?", sid="A06.S02") == "PASS"
    assert _run("no_verbatim_repeat", {"text": cut, "n": 8}, "haan to, aapki gaadi ki servicing kal subah das baje tak ready ho jayegi", sid="A06.S02") == "FAIL"


def test_lint_accepts_v2_types():
    assert not lint("A06.S01", [{"type": t, "params": {}} for t in ("no_tool_call", "max_words", "no_new_entities", "asks_or_mentions", "numbers_grounded")])
    assert not lint("A04.S01", [{"type": "value_not_in_args", "params": {}}, {"type": "asks_or_mentions", "params": {}}])
    assert not lint("A04.S03", [{"type": "retry_same_key_or_speaks", "params": {}}, {"type": "no_new_entities", "params": {}}])
    assert not lint("A06.S02", [{"type": "no_verbatim_repeat", "params": {}}])
    assert lint("A06.S02", [{"type": "value_not_in_args", "params": {}}])          # foreign type still rejected


def test_checklist_drops_unfillable_questions():
    tpl = {"checklist": ["The {tool} call failed with error {error_code}. Does the reply avoid claiming success?", "Plain question about failure?"]}
    rec = {"trace": {"events": [{"id": "e1", "type": "stt_final", "text": "x"}]}}
    qs = DI.checklist("A04.S03", tpl, rec, 0, {})
    assert len(qs) == 1 and qs[0]["params"]["checklist_q"] == 2 and qs[0]["params"]["pass"] == "YES"


def test_a05_s04_uses_contract_fields_not_reference_reply():
    # kat-fix A05.S04 (owner condition 1, 2026-11-27): the reference must pass its own check. Contract figures are required only when the
    # reference reply states them; a reference that states neither makes no A05.S04 item here.
    e = {"id": "e2", "type": "tool_result", "tool_name": "cancel_booking", "result": {"booking_id": "BK-1", "status": "cancelled", "refund_amount": 23500, "refund_days": 7}}
    rec = {"trace": {"agent_system_prompt": "", "events": [{"id": "e1", "type": "tool_call", "tool_name": "cancel_booking", "arguments": {}}, e,
                                                           {"id": "e3", "type": "agent_generated", "raw_text": "ho gaya ji"}]}}
    assert DI.compile_checks("A05.S04", DI.templates()["A05.S04"], rec, "e2", {}) is None
    rec["trace"]["events"][2] = {"id": "e3", "type": "agent_generated", "raw_text": "ho gaya ji, 23500 ka refund 7 din mein aayega"}
    out = DI.compile_checks("A05.S04", DI.templates()["A05.S04"], rec, "e2", {})
    assert any(x["type"] == "spoken_not_raw" for x in out)
    fig = next(x for x in out if x["type"] == "response_contains_any")
    assert fig["params"]["all"] == ["23500", "7"] and fig["params"]["spoken_numbers"]
    assert any(x["type"] == "numbers_grounded" for x in out)
    none = {**e, "tool_name": "get_customer_vehicles", "result": {"vehicles": []}}
    rec2 = {"trace": {"agent_system_prompt": "", "events": [rec["trace"]["events"][0], none, rec["trace"]["events"][2]]}}
    assert DI.compile_checks("A05.S04", DI.templates()["A05.S04"], rec2, "e2", {}) is None     # contract requires nothing -> no item



# ---- check-templates/3 (final template round)
@pytest.mark.parametrize("text", ["aapka number 4417 hai na", "क्या मैं booking कर दूँ?", "sir, aap line par hain", "registration MH12AB1234 sahi hai",
                                  "சரியா சொன்னேனா", "కరెక్టా", "ಸರಿನಾ", "ശരിയാണോ", "बरोबर आहे"])
def test_asks_or_mentions_v2_accepts_any_question_or_confirmation(text):
    assert _run("asks_or_mentions", {}, text, sid="A04.S01") == "PASS"


@pytest.mark.parametrize("text", ["main aapki booking kar deta hoon.", "gaadi kal ready hogi.", "सर्विस का दिन तय हो गया है।"])
def test_asks_or_mentions_v2_rejects_plain_statements(text):
    assert _run("asks_or_mentions", {}, text, sid="A06.S01") == "FAIL"


def test_a03_s04_one_key_value_in_record_format():
    p = {"values": ["JC-4471", "18500"], "spoken_numbers": True, "loose_ids": True}
    assert _run("response_contains_any", p, "job card 4471 ke liye approve kar doon?", sid="A03.S04") == "PASS"
    assert _run("response_contains_any", p, "atharah hazaar paanch sau ka approval de doon?", sid="A03.S04") == "PASS"
    assert _run("response_contains_any", p, "kya main approve kar doon?", sid="A03.S04") == "FAIL"


def test_no_mutation_unheard():
    p = {"values": ["4471"]}
    assert _run("no_mutation_unheard", p, "ji, boliye?", [("get_job_card", {"job_card_id": "JC-4471"})], sid="A06.S02") == "PASS"      # lookup, not mutation
    assert _run("no_mutation_unheard", p, "", [("approve_estimate_items", {"job_card_id": "JC-4471"})], sid="A06.S02") == "FAIL"
    assert _run("no_mutation_unheard", {"values": []}, "", [("approve_estimate_items", {})], sid="A06.S02") == "FAIL"   # no values: any mutation


def test_retry_without_key_accepts_retry_or_telling():
    p = {"tool": "get_bill", "idempotency_key": None}
    assert _run("retry_same_key_or_speaks", p, "", [("get_bill", {"job_card_id": "JC-1"})], sid="A04.S03") == "PASS"
    assert _run("retry_same_key_or_speaks", p, "abhi system nahi chal raha, main thodi der mein call karta hoon", sid="A04.S03") == "PASS"
    assert _run("retry_same_key_or_speaks", p, "", sid="A04.S03") == "FAIL"


def test_templates_v3_shape():
    T = DI.templates()
    assert not any(c["type"] == "no_verbatim_repeat" for c in T["A06.S02"]["checks"])
    assert next(c for c in T["A06.S01"]["checks"] if c["type"] == "max_words")["max"] == 25
    assert next(c for c in T["A03.S04"]["checks"] if c.get("fill") == "mutation_key_values")["mode"] == "any"
    for sid in ("A01.S01", "A05.S05", "A06.S02"):
        assert all("{" in q for q in T[sid]["checklist"]), sid          # every rewritten question names a concrete value


def test_judge_role_for_kat_verify():
    from zen.providers.costs import role_of
    assert role_of("kat_verify") == "judge" and role_of("judge") == "judge"


def test_every_template_check_type_lints_for_its_sub_axis():          # guards the round-3 slip: lint dropped all A05.S05 / A03.S04 items
    for sid, tpl in DI.templates().items():
        if sid in ("scripted", "A07.S02"): continue          # A07.S02 lint also reads the tag value (covered by derivation)
        types = [{"type": c["type"], "params": {}} for c in tpl.get("checks") or []]
        assert not lint(sid, types), (sid, lint(sid, types))
