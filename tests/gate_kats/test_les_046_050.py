"""KATs for LES-046 (fact references) and LES-050 (scenario business flow), from the re-pilot reviewer rejections of 2026-12-01."""
import copy
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "meta"))

from zen.fixtures import meta_mocks as M
from zen.meta import authoring as A
from zen.meta import compiler as C
from zen.meta import validators as V
from zen.meta.schemas import Scenario, SituationTemplate


def _sc(mutate):
    d = copy.deepcopy(M.scenarios()[0]); mutate(d); return d


def _steps(d): return d["paths"][0]["steps"]


@pytest.mark.parametrize("mutate,message", [
    (lambda d: d["tools"].append("send_quote_message"), "declared but no step calls it"),                    # scenarios-001: never sends the quote
    (lambda d: d["paths"][0]["exits"].pop("OC-RES"), "has no exit step"),                                     # scenarios-004: no exit
    (lambda d: d["paths"][0]["exits"].update({"OC-RES": "s6"}), "not called before its exit"),               # promised action not performed
    (lambda d: _steps(d)[1].update(kind="inform_result", tool="get_appointment"), "before it is called"),     # scenarios-003: told before lookup
    (lambda d: _steps(d)[6]["reuses"].append("callback_number"), "no earlier step captured"),                # scenarios-001: never gathered
    (lambda d: (_steps(d)[0]["slots"].append("mobile_otp"), _steps(d)[6]["reuses"].append("mobile_otp")), "OTP is never reused"),
])
def test_les050_business_flow_gaps_are_rejected(mutate, message):
    with pytest.raises(ValueError, match=message):
        Scenario.model_validate(_sc(mutate))


def test_les050_result_before_identity_is_rejected():
    def m(d):
        s = _steps(d); s[1], s[2], s[3] = s[2], s[3], s[1]               # look up and tell, verify afterwards
    with pytest.raises(ValueError, match="before identity is verified"):
        Scenario.model_validate(_sc(m))


def test_les050_declined_call_never_runs_the_commit_step():
    sc = Scenario.model_validate(M.scenarios()[0])
    dec = next(p for p in sc.paths if p.outcomes == ["OC-DEC"]); res = sc.paths[0]
    assert [s.id for s in dec.steps] == ["s1", "s2", "s3", "s4", "s5", "s6", "s10"] and not any(s.tool == "reschedule_appointment" for s in dec.steps)
    assert "s7" in [s.id for s in res.steps]
    import random
    from zen.meta.schemas import Composition
    comp = Composition(kind="single", direction="inbound", scenarios=["SC-M1"], edges=[])
    for o in ("OC-RES", "OC-DEC", "OC-ESC"):
        assert C._merged_path(comp, {"SC-M1": sc}, random.Random(1), o)[0].outcomes == [o]


def test_les050_rules_are_stated_to_the_author():
    text = A.rules_text("scenarios")
    for part in ("path.exits", "requires_tools", "called by some tool_call", "after verify_identity", "OTP is never reused"):
        assert part in text


def test_les046_no_literal_placeholder_when_no_fact_is_approved():
    assert "{fact:" not in A.fact_rule({}) and "NO fact reference" in A.fact_rule({})


def test_les046_approved_ids_are_listed_exactly():
    from types import SimpleNamespace as N
    text = A.fact_rule({"FACT-GST-1": N(status="approved", key="gst_rate_percent"), "FACT-X": N(status="candidate", key="x")})
    assert "{fact:FACT-GST-1} = gst_rate_percent" in text and "FACT-X" not in text


def test_les046_approved_ref_and_otps_are_not_leaks():
    t = SituationTemplate.model_validate(M.templates()[0]).model_copy(update={"agent_brief": "Explain the charge {fact:FACT-GST-1} and never ask for OTPs."})
    assert V.literal_leaks(t, {}) == []
    bad = t.model_copy(update={"agent_brief": "Explain {fact:lower case} now."})
    assert any("malformed slot" in x for x in V.literal_leaks(bad, {}))


def test_a20_record_slots_may_be_reused_but_never_asked():
    def outbound(d):
        d["record_slots"] = ["job_card_id"]; _steps(d)[2]["reuses"].append("job_card_id")
    Scenario.model_validate(_sc(outbound))                                     # the agent holds it: no need to ask first
    with pytest.raises(ValueError, match="already has from its records"):
        Scenario.model_validate(_sc(lambda d: (d.update(record_slots=["registration"]))))


def test_a20_path_cannot_open_with_a_close_step():
    with pytest.raises(ValueError, match="cannot open with a close"):
        Scenario.model_validate(_sc(lambda d: _steps(d)[0].update(kind="close")))


def test_a20_rules_are_stated_to_the_author():
    text = A.rules_text("scenarios")
    for part in ("record_slots", "never a close", "id string exactly as given"):
        assert part in text


def _compile_with(scenario_id, direction, record_slots, outcome="OC-RES"):
    import dataclasses
    from helpers import CALL_DATE, catalog, packs
    cat = catalog(); P = packs()
    cat = dataclasses.replace(cat, scenarios=[s.model_copy(update={"record_slots": record_slots}) if s.id == scenario_id else s for s in cat.scenarios],
                              edges=[])
    return C.compile_call(cat, "DEP-M-SERVICE", P["hi-IN"], list(P.values()), C.CoverageLedger(), seed=1, taken=set(), call_date=CALL_DATE,
                          start=scenario_id, direction=direction, outcome=outcome)


def test_a20_outbound_job_card_held_by_the_agent_compiles():
    ci = _compile_with("SC-M2", "outbound", ["job_card_id", "registration"])
    screen = ci.views.agent_view["runtime_context"]["records"][0]
    assert screen["job_card_id"] == ci.views.sandbox_state["job_card"]["job_card_id"]


@pytest.mark.parametrize("slot", ["registration", "preferred_date", "job_card_id"])
def test_a20_inbound_scenario_cannot_claim_what_only_the_caller_knows(slot):
    with pytest.raises(C.CompileError, match=f"record slot {slot} is not in the agent view of this inbound call"):
        _compile_with("SC-M4", "inbound", [slot])


def test_a20_inbound_agent_holds_the_caller_id_only():
    assert _compile_with("SC-M4", "inbound", ["caller_id"]).runtime_context["records"] == []


def test_a20_outbound_scenario_cannot_invent_a_held_value():
    with pytest.raises(C.CompileError, match="record slot loyalty_tier is not in the agent view"):
        _compile_with("SC-M2", "outbound", ["loyalty_tier"])


def test_a20_outbound_screen_does_not_depend_on_the_outcome():
    try:
        _compile_with("SC-M2", "outbound", ["job_card_id"], outcome="OC-DEC")     # the approve step is not run when declined
    except C.CompileError as e:
        assert "record slot" not in str(e)
