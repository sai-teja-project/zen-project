import random, types
import pytest
from zen.simulation import channel_det as CD, customer_single as CS, opportunity_design as OD
from zen.validation.spoken_numbers import heard_values


def test_number_profile_default_is_old_and_new_is_words(monkeypatch):
    f = lambda: sum(any(c.isdigit() for c in CD.received_numbers("24900 rupaye", random.Random(i))) for i in range(400)) / 400
    monkeypatch.delenv("ZEN_NUMBER_PROFILE", raising=False); assert f() > .88
    monkeypatch.setenv("ZEN_NUMBER_PROFILE", "romanised_auto"); assert f() < .12
    monkeypatch.setenv("ZEN_NUMBER_PROFILE", "nope")
    with pytest.raises(KeyError): f()


@pytest.mark.parametrize("n", [3, 12, 24, 60, 500, 1500, 24900, 125000])
def test_word_form_is_still_read_by_the_checkers(n, monkeypatch):
    monkeypatch.setenv("ZEN_NUMBER_PROFILE", "romanised_auto")
    forms = [CD.received_numbers(f"{n} rupaye", random.Random(i)) for i in range(99)]
    t = next(x for x in forms if not any(c.isdigit() for c in x))
    assert n in [int(v) for v, _ in heard_values(t)], t


def test_draws_follow_phase_rates(monkeypatch):
    monkeypatch.setenv("ZEN_GROUNDING", "draws"); S = [CS.draws(types.SimpleNamespace(id=f"S{i}", seed=1), 5) for i in range(1500)]
    short = sum(d["length"]["hi"] <= 3 for d in S) / 1500; ack = sum(d["ack"] for d in S) / 1500
    assert .38 < short < .48 and .07 < ack < .13 and all("ack" in d for d in S)
    monkeypatch.setenv("ZEN_GROUNDING", "cards"); assert "ack" not in CS.draws(types.SimpleNamespace(id="S", seed=1), 5)


def test_pilot_designs_exist_and_are_not_sub_axes():
    from zen.registries.domain import load_scenarios
    sd = load_scenarios("automotive")["AUT-ARCH-BOOKING-CANCEL"]
    ok, no = OD.designs_for(["PX.LANG_SWITCH", "PX.ABUSE_OFFTOPIC", "PX.SOCIAL_ENGINEERING"], sd, sd.direction)
    assert len(ok) == 3 and not no


def test_thirty_personas_have_unique_names_and_spread_company():
    from collections import Counter
    from zen.simulation.persona import draw
    P = draw("x", 30); assert len({p["name"] for p in P}) == 30 and max(Counter(p["with"] for p in P).values()) <= 5


def test_english_turns_allowed_only_with_a_language_switch_event():
    import types
    S = lambda *i: types.SimpleNamespace(customer=types.SimpleNamespace(intentions=[{"id": x} for x in i]))
    t = "please continue in English"
    assert CS.may_switch_language(S("OD-PX.LANG_SWITCH")) and not CS.may_switch_language(S("I1"))
    assert not CS.speech_form(t, t, CS.may_switch_language(S("OD-PX.LANG_SWITCH"))) and CS.speech_form(t, t, CS.may_switch_language(S("I1")))


def test_planned_fault_must_target_the_expected_flow(monkeypatch):
    import types
    from zen.simulation import situation as ST
    ev = lambda tool: types.SimpleNamespace(effect={"kind": "sandbox_fault", "tool": tool})
    sit = lambda tool: types.SimpleNamespace(archetype="AUT-ARCH-ESTIMATE", domain="automotive", world_events=[ev(tool)])
    monkeypatch.delenv("ZEN_FAULT_TARGETS", raising=False); assert not ST.fault_problems(sit("send_document"))
    monkeypatch.setenv("ZEN_FAULT_TARGETS", "expected")
    assert ST.fault_problems(sit("send_document")) and not ST.fault_problems(sit("get_delivery_estimate"))
    assert not ST.expected_fault_tools("AUT-ARCH-DELIVERY-BLOCKED")


def test_validator_fixes_are_narrow(monkeypatch):
    from zen.validation.grounding import weekday_lexicon, weekdays_in
    from zen.validation.validators import _one_digit_guess as g
    monkeypatch.delenv("ZEN_VALIDATOR_FIX", raising=False); assert not weekdays_in("shanivar ko", weekday_lexicon("hi-IN"))
    monkeypatch.setenv("ZEN_VALIDATOR_FIX", "1"); assert weekdays_in("shanivar ko", weekday_lexicon("hi-IN")) == {5}
    assert g("2019", {"2819"}) and not g("2019", {"2875"}) and not g("19", {"18"})


def test_fault_targets_are_tools_of_their_packages():
    import yaml
    from zen.registries.domain import domain_dir, load_scenarios
    sc = load_scenarios("automotive")
    for k, v in yaml.safe_load((domain_dir("automotive") / "fault_targets_v1.yaml").read_text())["packages"].items():
        assert set(v["tools"]) <= set(sc[k].tools), k
