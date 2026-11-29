"""behaviour-contracts/1 on Method C traces (offline): turn reconstruction from runtime events, receipt alignment with
fault receipts, strict provenance classes, stage separation, shadow mode never changing eligibility."""
import asyncio
import json
from dataclasses import asdict

from zen.evaluation.behaviour_contracts import provenance_class, provenance_report, trace_turns


def _rec():
    from tests.unit.test_author_mode import SIT, Scripted, _call
    from zen.simulation.author_mode import run_author
    from zen.simulation.situation import load
    call = _call(); call["turns"][4] = {"speaker": "customer", "said": "नहीं, 2210", "mode": "reply"}
    rec, _ = asyncio.run(run_author(load(SIT), Scripted(call), ["A04.S01"]))
    return json.loads(json.dumps(asdict(rec), default=str))


def test_trace_turns_from_runtime_events_and_receipts():
    r = _rec()
    turns, outcomes, stt_turn, first = trace_turns(r)
    assert [t["speaker"] for t in turns][:3] == ["customer", "agent", "customer"]
    assert turns[2]["recognised"] != turns[2]["said"]                 # recognition error preserved: said vs recognised
    tool_i = next(i for i, t in enumerate(turns) if t["speaker"] == "agent_tool")
    # the fixture passes 'vehicle_reg' (the tool expects 'registration'): the agent saw the sandbox error
    assert outcomes[tool_i].error["code"] == "INVALID_ARGUMENTS" and outcomes[tool_i].committed is False
    assert all(first[i].startswith("E") for i in first)


def test_world_event_receipts_do_not_misalign_results():
    r = _rec()
    r["receipts"] = [{"tool": "__world_event__", "arguments": {}, "observation": {"type": "world_event"}, "committed": True}] + r["receipts"]
    turns, outcomes, _, _ = trace_turns(r)
    tool_i = next(i for i, t in enumerate(turns) if t["speaker"] == "agent_tool")
    assert outcomes[tool_i].error["code"] == "INVALID_ARGUMENTS" and outcomes[tool_i].committed is False


def test_provenance_classes_are_strict_for_consequential_values():
    assert provenance_class("registration", "UP32EF2210", "loose_match") == "ambiguous"
    assert provenance_class("loan_amount", 1380000, "unverified_identifier") == "unsupported"
    assert provenance_class("make", "Maruti", "unverified") == "ambiguous"
    assert provenance_class("service_type", "towing", "loose_match") == "normalized"
    assert provenance_class("registration", "UP32EF2210", "spoken_digits") == "supported"
    assert provenance_class("loan_amount", 1380000, "derived_value") == "derived"


def test_corrected_registration_is_supported_from_visible_prefix():
    rep = provenance_report(_rec())
    reg = [a for a in rep["arguments"] if a["argument"] == "vehicle_reg"][0]
    assert reg["class"] == "supported" and rep["unsupported"] == []


def test_shadow_never_changes_eligibility():
    from zen.simulation.audit import eligibility_record, trace_gate
    r = _rec()
    e = eligibility_record(r)
    assert e["eligible"] == trace_gate(r)["eligible"] and e["provenance_shadow"]["mode"] == "shadow"


def test_committed_values_ignore_timestamp_hours_but_catch_dates_and_amounts():
    from zen.simulation.author_contracts import _committed_values
    assert 18 not in _committed_values({"when": "2026-11-16T18:00:00+05:30"})      # an hour is not the misheard date
    assert 18 in _committed_values({"date": "2026-11-18"})                          # the day of a committed date is
    assert 2810 in _committed_values({"registration": "UP32EF2810"})                # a committed corrupted identifier is
    assert 1380000 in _committed_values({"loan_amount": 1380000})
