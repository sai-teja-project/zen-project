"""Regression tests from the ORIGINAL failing traces of fresh-hi-r3 (2026-11-22). The fixtures are byte-identical copies
of the evidence records (never edited); they stay excluded by the gate."""
import json
import random
import types
from pathlib import Path


FIX = Path(__file__).parent / "fixtures/integrity"


def _rec(name):
    return json.loads((FIX / f"fresh_hi_r3_{name}.json").read_text())


def test_original_callback_defect_still_fails_the_gate_and_is_caught_by_the_self_check():
    from zen.schemas.trace import Trace
    from zen.simulation import self_check as SC
    from zen.simulation.audit import trace_gate
    from zen.simulation.situation import build, load, situations_dir
    rec = _rec("SYN-D06705B9")
    g = trace_gate(rec)
    assert not g["eligible"] and "validator:temporal_constraint_violated" in g["reasons"]
    t = Trace.model_validate(rec["trace"]); sit = load(situations_dir() / f"{rec['situation_id']}.yaml"); w = build(sit)
    i = [e.id for e in t.events].index("E19"); call = t.events[i]
    rt = types.SimpleNamespace(events=t.events[:i], clock=0)
    found = SC.findings(w, sit, rt, [{"type": "tool_call", "tool_name": call.tool_name, "arguments": call.arguments, "tool_call_id": "x"}])
    assert [f["code"] for f in found] == ["temporal_constraint_violated"]
    fixed = {**call.arguments, "when": call.arguments["when"].replace("T19:00", "T19:30")}
    assert SC.findings(w, sit, rt, [{"type": "tool_call", "tool_name": call.tool_name, "arguments": fixed, "tool_call_id": "x"}]) == []


def test_original_backchannel_cut_still_fails_the_validator_and_the_runtime_never_cuts_on_backchannels():
    from zen.simulation.audit import trace_gate
    from zen.simulation.runtime import Runtime
    assert "validator:interruption_structure" in trace_gate(_rec("SYN-D06705B9"))["reasons"]
    for seed in range(300):
        rt = Runtime("hi-IN", {"noise": "persistent", "line_quality": "intermittent"}, seed)
        out = rt.agent_speech("जी आपकी गाड़ी का काम आज शाम तक पूरा हो जाएगा और बिल व्हाट्सऐप पर आ जाएगा", {"mode": "backchannel", "utterance": "haan"})
        assert not out["cut"] and not any(e.type == "tts_interrupted" for e in rt.events)


def test_original_attribution_defect_stays_excluded_with_its_stored_agent_view():
    from zen.simulation.audit import trace_gate
    av = {"customer_fact_defects": [{"event_id": "E23", "kind": "customer_fact", "element": "and discs (I-3, 3600)"}]}
    g = trace_gate(_rec("SYN-2908CCCE"), av)
    assert not g["eligible"] and "agent_view:customer_fact@E23" in g["reasons"]


def test_self_check_feeds_back_unsupported_customer_facts_from_the_agent_view_verifier():
    import asyncio
    from zen.simulation import self_check as SC

    class V:
        async def complete(self, req):
            return types.SimpleNamespace(text='{"unsupported": [{"element": "he will check the discs", "kind": "customer_fact", "why": "never said"}]}', model="fake")
    w = types.SimpleNamespace(agent_system_prompt="prompt")
    rt = types.SimpleNamespace(events=[], clock=0)
    f = asyncio.run(SC.semantic_findings(w, rt, [{"type": "agent_generated", "speaker": "agent", "raw_text": "aap discs bhi check kar lenge"}], V()))
    assert f and f[0]["code"] == "unsupported_customer_fact" and "Decide again" in SC.feedback(f)


def test_rsa_branch_is_selected_from_the_problem_and_enforced():
    from zen.registries.domain import load_scenarios
    from zen.simulation.situation import branch_action_findings, branch_problems, select_branch
    sd = load_scenarios("automotive")["AUT-ARCH-RSA-EXPIRED"]
    b = select_branch(sd, random.Random(3))
    assert b["problem"] in sd.composition["branch_selection"]["problems"] and len(b["branch"]) == 1
    sit = types.SimpleNamespace(composition_branch={**b, "problem": "battery_dead", "branch": ["AUT-05-S2"],
                                                    "allowed": {"create_rsa_request": {"service_type": ["jump_start"]}}},
                                customer_reason_for_call="battery died, lights left on",
                                legitimate_outcomes=[{"outcome": "completed", "when": "they agree to the towing charge"}])
    assert any("contradicts" in p for p in branch_problems(sit, sd))
    tr = types.SimpleNamespace(events=[types.SimpleNamespace(type="tool_call", tool_name="create_rsa_request", id="E9",
                                                             arguments={"service_type": "towing"})])
    assert branch_action_findings(tr, sit)[0]["code"] == "branch_action_violation"


def test_eligibility_record_is_single_and_reports_generation_differences():
    from zen.simulation.audit import eligibility_record
    e = eligibility_record(_rec("SYN-D06705B9"), code_commit="test")
    assert e["eligible"] is False and e["at_generation"]["validator_errors"] == ["interruption_structure", "temporal_constraint_violated"]
    assert e["differs_from_generation"] == []


def test_transcript_format_keeps_identifier_letters_apart_from_spoken_digits():
    """final-smoke SYN-D12CAF39 a2: 'EF2210' became 'EFdo hazaar do sau das' and the agent's correct read-back of 2210 was
    flagged ungrounded. The formatter now separates letters and digits before spelling the number."""
    from zen.simulation.transcript_format import production_format
    from zen.validation.spoken_numbers import spoken_values
    out = production_format("EF2210. Check karke exact amount bata do.", "hi-IN")
    assert out.startswith("EF do hazaar") and spoken_values(out)[0][0] == 2210
