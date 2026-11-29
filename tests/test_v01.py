import types
from zen.simulation import customer_single as CS, opportunity_design as OD, realism_enforce as RE

def test_prec_covers_sending_only_in_contracts_3(monkeypatch):
    from zen.registries.domain import load_scenarios
    t = lambda: next(p.text for p in load_scenarios("automotive")["AUT-ARCH-DELIVERY-BLOCKED"].policies if p.id == "P-REC")
    monkeypatch.setenv("ZEN_DOMAIN_CONTRACTS", "2"); a = t(); monkeypatch.setenv("ZEN_DOMAIN_CONTRACTS", "3"); b = t()
    assert "never send documents, links or messages" in b and "never send" not in a and b.startswith(a.rstrip())

def test_caller_cannot_end_short_and_second_need(monkeypatch):
    d = {"short": True}; assert CS.early_end(d, "hang_up", "") and CS.early_end(d, "close", "") and not CS.early_end(d, "answer", "") and not CS.early_end({}, "hang_up", "")
    assert "one more small thing" in CS.draw_text({"move": "second_need", "length": {"lo": 5, "hi": 12}, "ack": False, "asks": False})

def test_filler_question_lint():
    assert RE.lint("आपकी booking हो गई है, और कुछ मदद करूँ?", may_ask=False) == ["filler_question"] and RE.lint("आपकी booking हो गई है, और कुछ मदद करूँ?") == []
    assert RE.lint("booking number बताइए, कौन सा है?", may_ask=False) == []
    assert .5 < sum(RE.may_ask(str(i)) for i in range(2000)) / 2000 < .58

def test_px_designs_map_to_real_sub_axes():
    from zen.qa.axes import registry
    for k, d in OD.registry()["designs"].items():
        if k.startswith("PX."): assert d["assess_as"] and set(d["assess_as"]) <= set(registry())

def test_single_caller_intentions_are_anchored(monkeypatch):
    import glob, json, os
    from zen.simulation.situation import load, situations_dir
    f = os.path.expanduser("~/zen_experiments/cplus-pilot30-20261124/calls/SYN-DE4EC098__F/SYN-DE4EC098__C__a1.json")
    if not os.path.exists(f):
        import pytest; pytest.skip("stored call not on this machine")
    r = json.load(open(f)); s = load(situations_dir() / "SYN-DE4EC098.yaml")
    monkeypatch.delenv("ZEN_ANCHOR_FIX", raising=False); assert "A08.S01" not in OD.realised_anchors(r, s)
    monkeypatch.setenv("ZEN_ANCHOR_FIX", "1"); assert "A08.S01" in OD.realised_anchors(r, s)


def test_scheduled_moves_text():
    d = {"length": {"lo": 4, "hi": 9}, "ack": False, "asks": False}
    assert "English only" in CS.draw_text({**d, "move": "lang_now"}) and "English only" in CS.draw_text({**d, "move": "lang_on"})


def test_judge_fix_is_off_by_default_and_mix_is_romanised(monkeypatch):
    from zen.evaluation import discovery as D
    from zen.evaluation.applicability import romanised_mix
    monkeypatch.delenv("ZEN_JUDGE_FIX", raising=False); monkeypatch.delenv("ZEN_ONLY_SUBAXES", raising=False)
    assert not D.judge_fix() and D.only_sub_axes() is None
    assert romanised_mix("haan mujhe booking cancel karna hai", "hi-IN") and not romanised_mix("haan theek hai", "hi-IN") and not romanised_mix("please cancel the booking", "hi-IN")
    monkeypatch.setenv("ZEN_ONLY_SUBAXES", "A01.S01,A07.S02"); assert D.only_sub_axes() == {"A01.S01", "A07.S02"}


def test_soft_length_never_forces_the_caller_to_stay(monkeypatch):
    monkeypatch.setenv("ZEN_CALL_LENGTH", "soft"); assert CS.ES_length_on() and not CS.early_end({"short": True}, "hang_up", "")
    monkeypatch.setenv("ZEN_CALL_LENGTH", "1"); assert CS.early_end({"short": True}, "hang_up", "")
