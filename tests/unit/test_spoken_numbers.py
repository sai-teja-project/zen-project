from zen.validation.spoken_numbers import spoken_values


def vals(t):
    return {v for v, _ in spoken_values(t)}


def test_hindi_and_code_mixed_number_words():
    assert 300000 in vals("तीन लाख")
    assert 350000 in vals("साढ़े तीन लाख")
    assert 225000 in vals("सवा दो लाख") and 150000 in vals("डेढ़ लाख")
    assert 319000 in vals("3 लाख 19 हज़ार") and 324000 in vals("3,24,000 वाला")
    assert (60000, "km") in spoken_values("सिक्स्टी थाउज़ेंड km") and (60000, "km") in spoken_values("sixty thousand km")
    assert 22000 in vals("बाईस हज़ार") and 25000 in vals("twenty five thousand")
    assert (60, "months") in spoken_values("60 महीने")


def test_km_reading_cannot_ground_a_rupee_argument():
    import json
    from zen.schemas.trace import Event
    from zen.validation.validators import ValidationReport, check_number_grounding
    from zen.simulation.situation import load, situations_dir, build
    w = build(load(situations_dir() / "SIT-SALES-01.yaml"))
    from zen.schemas.trace import Trace
    base = {"trace_id": "T", "family_id": "F", "scenario_id": w.scenario.id, "domain": "automotive", "language": "hi-IN",
            "mode": "naturalistic", "agent_system_prompt": "", "tools": [], "initial_state": {}, "events": [],
            "final_state": {}, "terminal_state": w.scenario.terminal_states[0],
            "provenance": {"generator": "t", "prompt_version": "t", "domain_registry_version": "t", "language_registry_version": "t",
                           "taxonomy_sha256": "t", "config_id": "c", "seed": 1}}
    def run(spoken, arg):
        ev = [Event(id="E1", type="stt_final", seq=0, timestamp_ms=0, text=spoken),
              Event(id="E2", type="tool_call", seq=1, timestamp_ms=1, tool_name="get_emi_quote", arguments={"loan_amount": arg, "tenure_months": 60})]
        t = Trace.model_validate({**base, "events": [e.model_dump() for e in ev]})
        r = ValidationReport(trace_id="T"); check_number_grounding(t, r)
        return {e.code for e in r.errors}
    assert "ungrounded_tool_argument" not in run("loan तीन लाख का चाहिए", 300000)
    assert "ungrounded_tool_argument" in run("गाड़ी तीन लाख km चली है", 300000)      # a km reading is not a loan amount
