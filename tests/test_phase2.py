import types

import pytest

from zen.evaluation import applicability as A
from zen.qa import funnel as F
from zen.simulation import audit, engine


def E(id, type, **k): return types.SimpleNamespace(**{"id": id, "type": type, "agent_visible": True, "text": None, "raw_text": None, "arguments": None, "result": None, "tool_name": None, **k})


RES = E("R", "tool_result", tool_name="get_booking", result={"waiting": 14, "balance": 312000})


def test_result_stays_pending_through_a_holding_line():
    assert A.pending_results([RES, E("H", "agent_generated", raw_text="एक second"), E("C", "stt_final", text="ok")]) == ["R"]
    assert A.pending_results([RES, E("H", "agent_generated", raw_text="चौदह हफ़्ते"), E("C", "stt_final", text="ok")]) == []
    assert A.pending_results([RES, E("H", "agent_generated", raw_text="3,12,000 बाकी है")]) == []


def test_newer_result_replaces_and_known_values_do_not_count():
    new = E("R2", "tool_result", tool_name="get_booking", result={"waiting": 9})
    assert A.pending_results([RES, new]) == ["R2"]
    assert A.pending_results([E("C", "stt_final", text="14 312000"), RES]) == []


def test_roman_time_words():
    assert A.ROMAN_TEMPORAL.search("kal 6 baje ke baad") and not A.ROMAN_TEMPORAL.search("haan theek hai")


ORDER = ["E1", "E2", "E3", "E4", "E5"]


def test_agent_failure_only_quarantines_later_decisions():
    s = audit.segment_gate({"reasons": ["semantic:fabrication@E3"]}, ORDER, {}, {"E3"})
    assert s["call_eligible"] and [audit.segment_allows(s, ORDER, b) for b in ORDER] == [True, True, False, False, False]


@pytest.mark.parametrize("reason,located", [("validator:hidden_reference_leak", {"hidden_reference_leak": ["E3"]}), ("validator:unbacked_record_claim", {}),
                                            ("semantic:information_leak@E3", {}), ("semantic:fabrication@E2", {})])
def test_integrity_or_unlocated_or_caller_defects_reject_the_call(reason, located):
    s = audit.segment_gate({"reasons": [reason]}, ORDER, located, {"E3"})
    assert not s["call_eligible"] and not audit.segment_allows(s, ORDER, "E1")


def test_spoken_format_slip_quarantines_nothing():
    s = audit.segment_gate({"reasons": ["conformance:tts_ascii_digits@E3"]}, ORDER, {}, {"E3"})
    assert s["call_eligible"] and s["quarantine_from"] is None


def test_names_and_off_domain_examples_never_reach_a_prompt(monkeypatch):
    w = [{"lines": [["agent", "Suresh ji boliye"]]}, {"lines": [["agent", "haan ji service kab"]]}, {"lines": [["agent", "yeh flat rent par"]]}]
    assert engine.exemplar_pool(w) == w[1:]
    monkeypatch.setenv("ZEN_EXEMPLAR_DOMAIN", "strict"); assert engine.exemplar_pool(w) == [w[1]]
    monkeypatch.setenv("ZEN_EXEMPLAR_FILTER", "off"); assert engine.exemplar_pool(w) == w


def test_requested_wait_is_not_a_timeout(monkeypatch):
    assert engine.hold_is_timeout({"chosen_act": "hold"})
    monkeypatch.setenv("ZEN_SILENCE_MODE", "typed"); assert not engine.hold_is_timeout({"chosen_act": "hold"})
    assert not engine.hold_is_timeout({"chosen_act": "silent"})


def test_unreviewed_marker_is_not_a_rejection():
    ev = [{"id": "E1", "type": "stt_final"}, {"id": "E2", "type": "agent_generated"}]
    d = {"discovery": {"boundaries": 1, "shortlist": [], "assessments": []}}
    assert F.status(d, ev, "E2", "A05.S05") == "not_shortlisted"
    assert F.status({"discovery": {}}, ev, "E2", "A05.S05") == "not_reviewed_call_gate"
    d["discovery"]["assessments"] = [{"boundary_event_id": "E1", "sub_axis_id": "A05.S05", "applicable": False}]
    assert F.status(d, ev, "E2", "A05.S05") == "reviewed_not_applicable"
    assert F.summary([("A07.S01", "not_shortlisted"), ("A05.S05", "qualified")])["markers"] == 1


def test_internal_identifiers_are_not_pending_content():
    assert A.pending_results([E("R", "tool_result", tool_name="send_document", result={"document_id": "DOC-0001"})]) == []
