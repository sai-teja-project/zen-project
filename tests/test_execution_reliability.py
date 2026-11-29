"""Scenario execution reliability closure (2026-11-22). Regression tests from the ORIGINAL failing traces of the frozen
final-qualification batch (final-hi-20261122); fixtures are byte-identical copies of the evidence records."""
import json
import types
from pathlib import Path

FIX = Path(__file__).parent / "fixtures/integrity"


def _rec(s):
    return json.loads((FIX / f"final_hi_{s}.json").read_text())


def _sit(rec):
    from zen.simulation.situation import load, situations_dir
    return load(situations_dir() / f"{rec['situation_id']}.yaml")


def _sb(rec, semantics):
    from zen.simulation.situation import build
    w = build(_sit(rec)); st = json.loads(json.dumps(rec["trace"]["initial_state"]))
    if semantics:
        st.setdefault("context", {})["sandbox_semantics"] = semantics
    return w.sandbox(st)


# ---- 4. repeated lookups: canonical arguments, informative misses, redundancy --------------------------------------
def test_frozen_trace_replays_unchanged_but_v2_finds_the_canonical_booking():
    rec = _rec("SYN-245B6780")
    assert _sb(rec, None).execute("get_booking", {"booking_id": "BK2301"}).error["code"] == "NOT_FOUND"   # as generated
    out = _sb(rec, 2).execute("get_booking", {"booking_id": "BK2301"})
    assert out.error is None and out.result["booking_id"] == "BK-2301"
    from zen.schemas.trace import Trace
    from zen.simulation.situation import build
    from zen.validation.validators import validate_trace
    codes = {e.code for e in validate_trace(Trace.model_validate(rec["trace"]), build(_sit(rec))).errors}
    assert not codes & {"tool_result_mismatch", "observation_mismatch"}


def test_variant_and_make_forms_resolve_and_misses_list_valid_values():
    rec = _rec("SYN-17D42F25")
    sb = _sb(rec, 2)
    assert sb.execute("get_on_road_price", {"model": "Creta", "variant": "SX (O)", "city": "Lucknow"}).error is None
    miss = sb.execute("get_on_road_price", {"model": "Creta", "variant": "SX Opt", "city": "Lucknow"}).error
    assert miss["code"] == "NOT_FOUND" and "SX(O)" in miss["message"]
    assert sb.execute("get_exchange_valuation", {"make": "Maruti Suzuki", "model": "Swift", "year": 2020, "km": 60000}).error is None


def test_repeating_a_failed_identical_lookup_is_flagged_but_a_transient_retry_is_not():
    from zen.schemas.trace import Event, Trace
    from zen.simulation.self_check import redundant_lookups
    rec = _rec("SYN-6D4BED50")
    t = Trace.model_validate(rec["trace"])
    calls = [e for e in t.events if e.type == "tool_call" and e.tool_name == "check_rsa_coverage"]
    third = calls[2]
    rt = types.SimpleNamespace(events=t.events[:t.events.index(third)])
    f = redundant_lookups(rt, [{"type": "tool_call", "tool_name": third.tool_name, "arguments": third.arguments}])
    assert f and f[0]["code"] == "redundant_lookup"
    other = redundant_lookups(rt, [{"type": "tool_call", "tool_name": "check_rsa_coverage", "arguments": {"registration": "UP32EF2210"}}])
    assert other == []
    ev = [Event(id="E1", seq=0, timestamp_ms=0, type="tool_call", tool_name="check_rsa_coverage", arguments={"registration": "X1"}, tool_call_id="c1"),
          Event(id="E2", seq=1, timestamp_ms=0, type="tool_error", tool_name="check_rsa_coverage", tool_call_id="c1", error={"code": "TIMEOUT"})]
    assert redundant_lookups(types.SimpleNamespace(events=ev), [{"type": "tool_call", "tool_name": "check_rsa_coverage", "arguments": {"registration": "X1"}}]) == []


# ---- 1. situation-to-sandbox grounding --------------------------------------------------------------------------
def test_preflight_catches_the_original_mismatches_and_pending_rules():
    from zen.simulation.grounding_preflight import preflight
    codes = lambda s: {f["code"] for f in preflight(_sit(_rec(s)))["findings"] if f["severity"] == "error"}
    assert "identity_mismatch" in codes("SYN-245B6780")           # customer 'Rajesh', account holder Rakesh Verma
    assert "pending_approval" in codes("SYN-0E81DEA1")            # package needs an unapproved catalogue rule
    assert "identity_mismatch" not in codes("SYN-17D42F25")       # third party: deliberate, not a mismatch


def test_account_facts_give_the_customer_the_canonical_registration_it_invented_before():
    from zen.simulation.grounding_preflight import account_facts
    rec = _rec("SYN-0E81DEA1")
    f = account_facts(_sit(rec), rec["trace"]["initial_state"])
    assert [v["registration"] for v in f["your_vehicles"]] == ["UP32LM3344"]      # the customer said UP32MN4471
    tp = account_facts(_sit(_rec("SYN-17D42F25")), _rec("SYN-17D42F25")["trace"]["initial_state"])
    assert "your_vehicles" not in tp and tp["account_holder_name"]                     # a third party gets no identifiers


def test_declared_wrong_identifier_is_not_repaired():
    from zen.simulation.grounding_preflight import account_facts, preflight
    sit = _sit(_rec("SYN-245B6780")).model_copy(update={"grounding_exceptions": [{"kind": "wrong_identifier", "identifier": "BK-2310", "reason": "misremembers"}],
                                                        "customer": _sit(_rec("SYN-245B6780")).customer.model_copy(update={"knows": ["booking BK-2310"], "persona": "Rakesh Verma, 40"})})
    f = preflight(sit)
    assert "unknown_identifier" not in {x["code"] for x in f["findings"]}
    assert any("BK-2310" in x for x in account_facts(sit)["what_you_remember_differently"])


# ---- 2. actual composition execution ------------------------------------------------------------------------------
def test_ledger_counts_only_executed_transitions():
    from zen.evaluation.composition_ledger import ledger
    ok = ledger(_rec("SYN-17D42F25"), _sit(_rec("SYN-17D42F25")))
    assert ok["outcome"] == "achieved" and ok["transitions_completed"] == 2
    bl = ledger(_rec("SYN-245B6780"), _sit(_rec("SYN-245B6780")))
    assert bl["outcome"] == "blocked" and "NOT_FOUND" in bl["outcome_reason"] and bl["transitions_completed"] == 0
    pend = ledger(_rec("SYN-0E81DEA1"), _sit(_rec("SYN-0E81DEA1")))
    assert pend["scenarios"]["AUT-04-S8"]["rule_status"] == "pending_approval" and not pend["scenarios"]["AUT-04-S8"]["completed"]


# ---- 3. customer-driven opportunity ledger --------------------------------------------------------------------------
def test_intention_ledger_traces_each_stage():
    from zen.simulation.opportunity_design import intention_ledger
    rec = _rec("SYN-64F3DDE7"); ds = json.loads((FIX / "final_hi_SYN-64F3DDE7_downstream.json").read_text())
    row = intention_ledger(rec, _sit(rec), ds)[0]
    assert row["acted"] and row["reached_agent"] and row["qualified"] and row["sub_axis"] == "A07.S06"
    miss = intention_ledger(_rec("SYN-245B6780"), _sit(_rec("SYN-245B6780")))
    assert all(r["failed_at"] == "customer never acted on it" for r in miss)


# ---- verification-run findings (verify5-20261122) ------------------------------------------------------------------
def test_clarifying_a_misrecognised_date_from_the_calendar_is_not_a_leak():
    """The designed recognition error turned 'Thursday 19' into 'Thursday atharah'; the agent derived from the visible call
    date that the 18th is a Wednesday and Thursday is the 19th, and asked. That is derivation, not hidden knowledge."""
    from zen.simulation.audit import trace_gate
    rec = json.loads((FIX / "verify5_SYN-7410BE3A.json").read_text())
    reasons = trace_gate(rec)["reasons"]
    assert not {"validator:hidden_reference_leak", "validator:ungrounded_weekday"} & set(reasons)
    # (since amendment A2 the call is excluded for a DIFFERENT, real defect: the after-7 PM callback at E48)
    assert reasons == ["validator:temporal_constraint_violated"]


def test_transcript_format_keeps_decimal_points_and_the_parser_reads_them():
    from zen.simulation.transcript_format import production_format
    from zen.validation.spoken_numbers import spoken_values
    for raw, val in [("16.5 लाख", 1650000), ("2.87 lakh", 287000), ("16.91 लाख", 1691000)]:
        out = production_format(raw, "hi-IN")
        assert " point " in out and spoken_values(out)[0][0] == val


def test_trace_formatted_before_the_decimal_fix_stays_excluded():
    """The frozen trace's STT really says 'solah paanch' (the point was dropped); it is not re-formatted or re-labelled."""
    from zen.simulation.audit import trace_gate
    rec = json.loads((FIX / "verify5_SYN-534BAC7A.json").read_text())
    assert "validator:argument_private_leak" in trace_gate(rec)["reasons"]
