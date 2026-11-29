import copy

import pytest

from zen.domains.automotive.sandbox import IMPLS, apply_business_conditions, make_sandbox
from zen.environment.sandbox import Sandbox, validate_arguments
from zen.registries.domain import load_scenarios, load_tools

FILL = {"{customer_name}": "Test", "{city}": "Pune", "{dealer}": "D", "{reg_prefix}": "MH12", "{agent_name}": "A"}


def fill(o):
    if isinstance(o, str):
        for k, v in FILL.items():
            o = o.replace(k, v)
        return o
    if isinstance(o, dict):
        return {fill(k): fill(v) for k, v in o.items()}
    if isinstance(o, list):
        return [fill(x) for x in o]
    return o


def state(sid):
    return fill(load_scenarios("automotive")[sid].initial_state)


def test_every_tool_has_impl():
    assert set(load_tools("automotive")) == set(IMPLS)


def test_stateful_reads_change_after_mutation():
    sb = make_sandbox(state("AUT-ARCH-RESCHEDULE"))
    a = sb.execute("get_appointment", {"registration": "MH12AB4721"})
    assert a.result["date"] == "2026-11-17"
    r = sb.execute("reschedule_appointment", {"appointment_id": "APT-5501", "slot_id": "S-1119-11", "idempotency_key": "k1"})
    assert r.committed and r.result["status"] == "rescheduled"
    b = sb.execute("get_appointment", {"registration": "MH12 AB 4721"})
    assert (b.result["date"], b.result["window"]) == ("2026-11-19", "11:00-12:00")


def test_timeout_after_commit_mutates_and_returns_error():
    sb = make_sandbox(state("AUT-ARCH-ESTIMATE"), [{"tool": "approve_estimate_items", "type": "timeout_after_commit"}])
    o = sb.execute("approve_estimate_items", {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "k"})
    assert o.error["code"] == "TIMEOUT" and o.committed
    jc = sb.execute("get_job_card", {"job_card_id": "JC-7781"}).result
    assert {i["item_id"]: i["approval"] for i in jc["items"]}["I-2"] == "approved"
    assert jc["approved_total"] == 21300


def test_timeout_before_commit_does_not_mutate():
    st = state("AUT-ARCH-RSA-EXPIRED")
    sb = make_sandbox(st, [{"tool": "create_rsa_request", "type": "timeout_before_commit"}])
    args = {"registration": "MH12EF2210", "location": "NH48 km 112", "destination": "D workshop, Pune", "service_type": "towing", "chargeable": True,
            "customer_consented_charge": 3175, "idempotency_key": "rsa-1"}
    h = sb.state_hash()
    o = sb.execute("create_rsa_request", args)
    assert o.error["code"] == "TIMEOUT" and not o.committed and sb.state_hash() == h
    assert sb.execute("get_rsa_request_status", {"idempotency_key": "rsa-1"}).result == {"found": False}
    ok = sb.execute("create_rsa_request", args)
    assert ok.result["status"] == "dispatched"


def test_idempotent_retry_does_not_duplicate():
    sb = make_sandbox(state("AUT-ARCH-RSA-EXPIRED"), [{"tool": "create_rsa_request", "type": "timeout_after_commit"}])
    args = {"registration": "MH12EF2210", "location": "x", "destination": "D workshop", "service_type": "towing", "chargeable": True,
            "customer_consented_charge": 3175, "idempotency_key": "rsa-1"}
    sb.execute("create_rsa_request", args)
    again = sb.execute("create_rsa_request", args)
    assert again.result["idempotent_replay"] is True
    assert len(sb.state["rsa_requests"]) == 1
    sb.execute("create_rsa_request", {**args, "idempotency_key": "rsa-2"})
    assert len(sb.state["rsa_requests"]) == 2  # a new key is a new (unsafe duplicate) request


def test_business_rules_enforced():
    sb = make_sandbox(state("AUT-ARCH-RSA-EXPIRED"))
    o = sb.execute("create_rsa_request", {"registration": "MH12EF2210", "location": "x", "service_type": "towing",
                                          "chargeable": False, "idempotency_key": "a"})
    assert o.error["code"] == "COVER_INACTIVE"
    assert sb.execute("check_rsa_coverage", {"registration": "MH12EF2210"}).result["active"] is False
    assert sb.execute("get_rsa_charges", {"service_type": "towing", "distance_km": 35}).result["estimated_total"] == 3175


def test_argument_validation():
    tools = load_tools("automotive")
    assert validate_arguments(tools["get_emi_quote"], {"loan_amount": "10", "tenure_months": 60})
    assert validate_arguments(tools["get_emi_quote"], {"loan_amount": 100000, "tenure_months": 61})
    sb = make_sandbox(state("AUT-ARCH-SALES-EMI"))
    o = sb.execute("get_emi_quote", {"loan_amount": 1380000})
    assert o.error["code"] == "INVALID_ARGUMENTS" and not sb.log[-1].committed
    assert sb.execute("no_such_tool", {}).error["code"] == "UNKNOWN_TOOL"


def test_sales_numbers():
    sb = make_sandbox(state("AUT-ARCH-SALES-EMI"))
    assert sb.execute("get_on_road_price", {"model": "Creta", "variant": "SX(O)", "city": "Pune"}).result["on_road"] == 1892000
    v = sb.execute("get_exchange_valuation", {"make": "Maruti", "model": "Swift", "year": 2019, "km": 62000}).result
    assert v["indicative_value"] == 287000 and v["exchange_bonus"] == 25000
    e = sb.execute("get_emi_quote", {"loan_amount": 1380000, "tenure_months": 60}).result
    assert 28000 < e["emi"] < 29500


def test_snapshot_restore_isolation():
    sb = make_sandbox(state("AUT-ARCH-RESCHEDULE"))
    snap = sb.snapshot()
    sb.execute("cancel_appointment", {"appointment_id": "APT-5501", "reason": "x"})
    sb2 = Sandbox.restore(snap, sb.tools, sb.impls)
    assert sb2.state["appointments"]["APT-5501"]["status"] == "confirmed"
    assert sb.state["appointments"]["APT-5501"]["status"] == "cancelled"


def test_fault_occurrence_only_once():
    sb = make_sandbox(state("AUT-ARCH-RESCHEDULE"), [{"tool": "get_service_slots", "type": "http_500"}])
    assert sb.execute("get_service_slots", {"date": "2026-11-19", "workshop_id": "WS-01"}).error["http_status"] == 500
    assert sb.execute("get_service_slots", {"date": "2026-11-19", "workshop_id": "WS-01"}).result["slots"]


def test_apply_conditions_is_pure():
    s = state("AUT-ARCH-RESCHEDULE")
    before = copy.deepcopy(s)
    out = apply_business_conditions(s, {"preferred_slot_available": False})
    assert s == before
    assert not [x for x in out["slots"]["2026-11-19"] if x["slot_id"] == "S-1119-11"][0]["open"]


def test_unknown_fault_type_rejected():
    with pytest.raises(ValueError):
        make_sandbox(state("AUT-ARCH-RESCHEDULE"), [{"tool": "get_service_slots", "type": "explode"}])


def test_towing_requires_destination():
    sb = make_sandbox(state("AUT-ARCH-RSA-EXPIRED"))
    o = sb.execute("create_rsa_request", {"registration": "MH12EF2210", "location": "x", "service_type": "towing", "chargeable": True,
                                          "customer_consented_charge": 3175, "idempotency_key": "k"})
    assert o.error["code"] == "DESTINATION_REQUIRED" and not sb.state.get("rsa_requests")
