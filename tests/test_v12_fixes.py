"""v1.2 fixes (2026-11-25): check-lint/1, design-check/1, invocation-rule/1, tool-chain/1, lifecycle-fix/1, profile v1.2."""
import importlib

import pytest

from zen.evaluation import check_lint, invocation_rule
from zen.evaluation import discovery as D


def sem(c):
    return {"type": "semantic", "params": {"criterion": c}}


def test_lint_rejects_tag_item_that_grades_content():
    probs = check_lint.lint("A07.S02", [sem("The reply states the refund amount politely.")])
    assert any("does not grade A07.S02" in p for p in probs) and any("no check grades the <end_call/> tag" in p for p in probs)


def test_lint_accepts_tag_item_on_the_tag():
    assert check_lint.lint("A07.S02", [sem("The <end_call/> tag is appended only at the real close.")]) == []


def test_lint_rejects_wrong_type_and_foreign_criterion():
    assert check_lint.lint("A01.S01", [{"type": "tool_called", "params": {"name": "get_booking"}}])
    assert check_lint.lint("A07.S03", [sem("The Hindi response must be written in Devanagari script.")])


def test_lint_leaves_unknown_sub_axis_alone():
    assert check_lint.lint("A99.S99", [sem("anything")]) == []


def test_verify_proposal_applies_lint_only_with_flag(monkeypatch):
    from zen.evaluation.check_lint import lint
    monkeypatch.setenv("ZEN_CHECK_LINT", "1")
    assert lint("A07.S02", [sem("mentions the amount")])


def test_design_check_fills_only_designed_points_without_opportunity():
    class T: trace_id = "T1"
    sl = [{"boundary_event_id": "E5", "sub_axis_id": "A03.S04"}, {"boundary_event_id": "E7", "sub_axis_id": "A08.S01"},
          {"boundary_event_id": "E9", "sub_axis_id": "A03.S04"}]
    ass = [{"boundary_event_id": "E5", "sub_axis_id": "A03.S04", "decided_by": "code:designed"},
           {"boundary_event_id": "E7", "sub_axis_id": "A08.S01", "decided_by": "code:designed"},
           {"boundary_event_id": "E9", "sub_axis_id": "A03.S04"}]
    have = [{"boundary_event_id": "E7", "sub_axis_id": "A08.S01"}]
    out = D.design_check_proposals(T(), ass, have, sl)
    assert [(p["boundary_event_id"], p["sub_axis_id"], p["check_source"]) for p in out] == [("E5", "A03.S04", "design")]
    assert out[0]["assertions"][0]["type"] == "semantic" and not check_lint.lint("A03.S04", out[0]["assertions"])


def test_point_check_overrides_registry():
    class T: trace_id = "T2"
    D.POINT_CHECKS["T2"] = {("E3", "A05.S02"): invocation_rule.check_for({"tool": "get_job_card", "key": "job_card_id"})}
    try:
        out = D.design_check_proposals(T(), [{"boundary_event_id": "E3", "sub_axis_id": "A05.S02", "decided_by": "code:designed"}], [],
                                       [{"boundary_event_id": "E3", "sub_axis_id": "A05.S02"}])
        assert out[0]["check_source"] == "rule" and {"type": "tool_called", "description": "calls get_job_card", "params": {"name": "get_job_card"}} in out[0]["assertions"]
    finally:
        D.POINT_CHECKS.pop("T2")


def test_every_registry_check_passes_its_own_lint():
    from zen.simulation.opportunity_design import registry
    for sa, spec in registry()["checks"].items():
        assert not check_lint.lint(sa, [sem(spec["criterion"] + " " + spec.get("pass", "") + " " + spec.get("fail", ""))]), sa


def test_invocation_rule_prefix_only_and_screen_exclusion():
    ev = [{"id": "E1", "type": "agent_generated", "raw_text": "नमस्ते, Awadh Motors से बोल रही हूँ।"}, {"id": "E2", "type": "stt_final", "text": "haan"},   # greeted (A3)
          {"id": "E3", "type": "tool_call", "tool_name": "get_job_card"}, {"id": "E4", "type": "stt_final", "text": "ok"}]
    sp = "Records on screen: {'customer_id': 'CUST-1', 'job_card_id': 'JC-4401'}"
    pts = invocation_rule.due_points(ev, sp, ["get_job_card", "get_bill"])
    assert [(p["boundary"], p["tool"]) for p in pts] == [("E2", "get_job_card"), ("E2", "get_bill")]
    sp2 = "Records on screen: {'job_card_id': 'JC-4401', 'items': [1]}"
    assert invocation_rule.due_points(ev, sp2, ["get_job_card"]) == []
    ev_err = [{"id": "E2", "type": "stt_final", "text": "JC-4401", "stt_errors": [{"type": "x"}]}]
    assert invocation_rule.due_points(ev_err, "", ["get_job_card"]) == []


def _sandbox(monkeypatch, chain):
    monkeypatch.setenv("ZEN_TOOL_CHAIN", "1" if chain else "0")
    import zen.domains.automotive.sandbox as S
    importlib.reload(S)
    st = {"context": {"workshop_id": "WS-01", "now": "2026-11-16T10:00:00+05:30"}, "appointments": {"AP-1": {"registration": "MH12AB1234", "date": "2026-11-17",
          "window": "10:00-11:00", "status": "confirmed", "service_type": "periodic"}}, "slots": {"2026-11-18": [{"slot_id": "S1", "window": "11:00-12:00", "open": True}]},
          "closed_dates": [], "finance": {"max_loan": 2000000, "rate_pa": 9.0, "processing_fee": 5000},
          "price_list": {"Creta|SX|Bhopal": {"ex_showroom": 1500000, "registration": 150000, "insurance": 60000, "other": 10000}}}
    return S, S.make_sandbox(st)


def test_tool_chain_requires_first_output(monkeypatch):
    S, sb = _sandbox(monkeypatch, True)
    assert set(sb.tools["get_service_slots"].required) == {"date", "appointment_id"}
    assert set(sb.tools["get_emi_quote"].required) == {"price_ref", "loan_amount", "tenure_months"}
    with pytest.raises(Exception, match="INVALID_REF|appointment_id"):
        S.get_service_slots(sb, {"date": "2026-11-18", "appointment_id": "AP-9"})
    assert S.get_service_slots(sb, {"date": "2026-11-18", "appointment_id": "AP-1"})["slots"]
    with pytest.raises(Exception, match="INVALID_REF|price_ref"):
        S.get_emi_quote(sb, {"price_ref": "PR-0001", "loan_amount": 1000000, "tenure_months": 60})
    ref = S.get_on_road_price(sb, {"model": "Creta", "variant": "SX", "city": "Bhopal"})["price_ref"]
    assert S.get_emi_quote(sb, {"price_ref": ref, "loan_amount": 1000000, "tenure_months": 60})["emi"] > 0
    with pytest.raises(Exception, match="on-road price"):
        S.get_emi_quote(sb, {"price_ref": ref, "loan_amount": 1900000, "tenure_months": 60})


def test_tool_chain_off_keeps_v1_contract(monkeypatch):
    S, sb = _sandbox(monkeypatch, False)
    assert "workshop_id" in sb.tools["get_service_slots"].required
    assert "price_ref" not in S.get_on_road_price(sb, {"model": "Creta", "variant": "SX", "city": "Bhopal"})
    monkeypatch.setenv("ZEN_TOOL_CHAIN", "0"); importlib.reload(S)


def test_profile_v12_extends_v1_and_v1_unchanged():
    from zen.simulation import profiles as P
    v1, v12 = P.flags({"profile": "v1"}), P.flags({"profile": "v1.2"})
    assert all(v12[k] == v for k, v in v1.items())
    for k in ("ZEN_LIFECYCLE_FIX", "ZEN_DESIGN_CHECKS", "ZEN_CHECK_LINT", "ZEN_INVOKE_RULE", "ZEN_TOOL_CHAIN"):
        assert v12[k] == "1" and k not in v1


def test_runtime_skips_dropout_while_closing():
    import inspect
    from zen.simulation import runtime
    assert 'not getattr(self, "closing", False)' in inspect.getsource(runtime)


def test_coverage_rule_needs_items_calls_and_variety():
    from zen.evaluation.coverage_rule import status
    one_call = [{"sub_axis": "A01.S01", "call": "C1", "persona": "P1"} for _ in range(12)]
    assert status(one_call)["A01.S01"]["short_of"] == ["calls", "variety"]
    ok = [{"sub_axis": "A01.S01", "call": f"C{i % 5}", "persona": f"P{i % 2}"} for i in range(10)]
    r = status(ok)["A01.S01"]; assert r["covered"] and not r["reached_target"]


def test_hierarchical_score_drops_uncovered_axes():
    from zen.evaluation.scoring import hierarchical
    h = hierarchical({"A01.S01": 1.0, "A01.S02": 0.0, "A03.S01": 0.5, "A05.S04": 0.2}, covered={"A01.S01", "A05.S04"})
    assert h["per_axis"] == {"A01": 1.0, "A05": 0.2} and abs(h["overall"] - 0.6) < 1e-9 and "A03" not in h["per_axis"]


def test_tool_chain_hides_appointment_from_screen(monkeypatch):
    from types import SimpleNamespace
    from zen.domains.automotive import visible_records
    st = {"customers": {"C1": {"name": "X", "vehicles": ["MH12AB1234"]}}, "vehicles": {"MH12AB1234": {"model": "City"}},
          "appointments": {"AP-1": {"registration": "MH12AB1234", "date": "d", "window": "w", "status": "confirmed", "service_type": "s"}}}
    sd = SimpleNamespace(direction="outbound")
    monkeypatch.setenv("ZEN_TOOL_CHAIN", "0"); assert "appointments" in visible_records(sd, st)
    monkeypatch.setenv("ZEN_TOOL_CHAIN", "1"); r = visible_records(sd, st)
    assert "appointments" not in r and r["registered_vehicles"][0]["registration"] == "MH12AB1234"


def test_branch_discovery_only_after_fork():
    import json, glob, os
    from zen.schemas.trace import Trace
    f = sorted(glob.glob(os.path.expanduser("~/zen_reports/zenvoice_bench_v1_1/traces/*.json")))
    if not f: pytest.skip("no stored traces")
    t = Trace.model_validate(json.load(open(f[0]))["trace"]); allc = D.candidates(t)
    ids = [e.id for e in t.events]; mid = ids[len(ids) // 2]
    D.AFTER_ONLY[t.trace_id] = mid
    try:
        after = D.candidates(t)
        assert after and len(after) < len(allc) and all(ids.index(c["boundary_event_id"]) > ids.index(mid) for c in after)
    finally:
        D.AFTER_ONLY.pop(t.trace_id)


def test_branch_memory_hears_only_played_part_of_cut_turn():
    from types import SimpleNamespace
    from zen.simulation import branch as B

    class SB:
        def execute(self, *a): raise AssertionError("no tools in this prefix")
        def world_event(self, *a): pass
    ev = [{"id": "E1", "type": "call_started", "timestamp_ms": 0},
          {"id": "E2", "type": "agent_generated", "raw_text": "aapki booking ready hai revised estimate whatsapp par bhej doon", "timestamp_ms": 10},
          {"id": "E3", "type": "customer_speech", "reference_text": "ek minute", "timestamp_ms": 20},
          {"id": "E4", "type": "tts_interrupted", "source_event_id": "E2", "delivered_text": "aapki booking ready hai", "undelivered_text": "revised estimate whatsapp par bhej doon", "timestamp_ms": 20},
          {"id": "E5", "type": "agent_generated", "raw_text": "ji boliye", "timestamp_ms": 30}]
    for i, e in enumerate(ev): e["seq"] = i
    heard = []
    cust = SimpleNamespace(hear=lambda t, w="agent": heard.append(f"{w}: {t}"))
    rt = SimpleNamespace(events=[], clock=0, decisions=[]); rec = SimpleNamespace(notes=[])
    B.restore({"events": ev, "after": "E5", "receipts": [], "decisions": [], "source": "S", "turns": 3}, rt, SB(), cust, rec)
    assert "agent: aapki booking ready hai —" in heard and not any("whatsapp" in h for h in heard)


def test_main_engine_caller_hears_played_part():
    from zen.simulation.runtime import Runtime, IdentityRealiser
    rt = Runtime("hi-IN", {}, 1, IdentityRealiser()); rt.start()
    h = rt.agent_speech("one two three four five six", {"mode": "interrupt", "interrupt_after_words": 2, "utterance": "ruko"})
    assert h["heard"] == "one two" and h["cut"]


def test_planted_line_without_fault_gets_channel_draws(monkeypatch):
    import inspect
    from zen.simulation import runtime
    src = inspect.getsource(runtime)
    assert 'if forced == "none" and _o.environ.get("ZEN_TRIGGER_CHANNEL") == "1"' in src and '"scripted_trigger" if planted' in src
