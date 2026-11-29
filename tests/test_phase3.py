import types

import pytest

from zen.evaluation import applicability as A
from zen.evaluation import contracts as C
from zen.registries.domain import apply_overlay, load_scenarios
from zen.simulation import engine
from zen.simulation.situation import build, load, situations_dir
from tests.test_phase2 import E, RES


def test_production_excerpts_are_off_by_default(monkeypatch):
    monkeypatch.delenv("ZEN_EXEMPLARS_AUTHORISED", raising=False)
    assert engine.exemplar_block("S", path="/nonexistent") == ("", [])


def test_text_only_result_stays_a_candidate_until_replaced():
    r = E("R", "tool_result", tool_name="get_complaint", result={"status": "parts awaited"})
    say = E("H", "agent_generated", raw_text="एक minute")
    assert A.pending_results([r, say, E("C", "stt_final", text="ok")]) == ["R"]
    n = E("R2", "tool_result", tool_name="get_complaint", result={"status": "closed"})
    assert A.pending_results([r, say, n]) == ["R2"]


def test_delayed_delivery_is_a_structural_candidate(monkeypatch):
    from zen.schemas.trace import Opportunity
    o = Opportunity(id="X", boundary_event_id="E1", sub_axis_ids=["A05.S04"], execution_scope="single_response")
    t = types.SimpleNamespace()
    base = {"spoken_reply_expected", "customer_input_at_boundary", "tool_result_in_prefix"}
    assert A.decide(t, 0, o, base).rejected["A05.S04"].startswith("1-trigger")
    r = A.decide(t, 0, o, base | {"tool_result_unconveyed"})
    assert "A05.S04" in r.applicable or r.rejected["A05.S04"].startswith("5-evidence")


def test_contracts_default_unchanged_and_v2_resolves(monkeypatch):
    monkeypatch.delenv("ZEN_DOMAIN_CONTRACTS", raising=False)
    a = load_scenarios("automotive"); assert "get_customer_vehicles" not in a["AUT-ARCH-RSA-EXPIRED"].tools
    monkeypatch.setenv("ZEN_DOMAIN_CONTRACTS", "2"); b = load_scenarios("automotive")
    assert {p.id for p in b["AUT-ARCH-RSA-EXPIRED"].policies} >= {"P0", "P4", "P5", "P6", "P7"} and "112" in b["AUT-ARCH-RSA-EXPIRED"].workflow[0]
    assert "ecap" not in " ".join(b["AUT-GRD-C22"].workflow)


def test_rsa_recovery_path_and_wait_field_execute(monkeypatch):
    monkeypatch.setenv("ZEN_DOMAIN_CONTRACTS", "2")
    w = build(load(situations_dir() / "SYN-EB9F4C0B.yaml")); sb = w.sandbox()
    assert sb.execute("check_rsa_coverage", {"registration": "UP32EF2270"}).error
    v = sb.execute("get_customer_vehicles", {"customer_id": "CUST-1004"})
    assert v.error is None and not sb.execute("check_rsa_coverage", {"registration": v.result["vehicles"][0]["registration"]}).error
    assert sb.execute("create_rsa_request", {"registration": "UP32EF2270", "location": "x", "service_type": "towing", "chargeable": True, "idempotency_key": "k"}).error
    s = load(situations_dir() / "SYN-F42CFD41.yaml"); w = build(s)
    b = w.sandbox().execute("get_booking", {"booking_id": "BK-2301"}).result
    assert b["estimated_remaining_wait_weeks"] == 14 and "waiting_weeks" not in b
    assert not any("14 weeks" in x.text for x in s.customer.beliefs)


def test_overlay_fails_loudly_on_a_stale_text():
    with pytest.raises(ValueError):
        apply_overlay({"workflow": ["a"], "tools": []}, {"workflow_replace": {"b": "c"}})


def test_eval_contracts_v2(monkeypatch):
    monkeypatch.delenv("ZEN_EVAL_CONTRACTS", raising=False); old = C.contracts()["A03.S01"]["observable_when"]
    monkeypatch.setenv("ZEN_EVAL_CONTRACTS", "2")
    assert C.contracts()["A03.S01"]["observable_when"] != old and C.contracts()["A03.S01"]["status"] == "supported"
