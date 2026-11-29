"""FINAL PLAN A5: v2-gates/1."""
from types import SimpleNamespace
from zen.engine.v2_gates import gate, planted_issues

EV = [{"id": "E0", "type": "agent_generated"}, {"id": "E1", "type": "no_input"}, {"id": "E2", "type": "stt_final", "stt_errors": [{"type": "numeric"}]},
      {"id": "E3", "type": "tool_error", "tool_name": "get_bill"}]
PLAN = {"conditions": [{"sub_axis": "A06.S01", "condition": "call_event:no_input", "locator": "no_input"},
                       {"sub_axis": "A04.S03", "condition": "tool_fault:get_bill", "locator": "tool_error_answered"}]}


def test_planted_realised_before_boundary():
    loc = [("no_input", "E1", {}), ("tool_error_answered", "E3", {})]
    assert not planted_issues(PLAN, {"events": EV}, {}, loc)
    assert planted_issues(PLAN, {"events": EV}, {}, [("no_input", "E1", {})])                              # fault boundary missing
    assert planted_issues(PLAN, {"events": EV[:1]}, {}, loc)                                               # no evidence events


def test_one_target_per_boundary():
    plan = {"conditions": [{"sub_axis": "A06.S01", "condition": "call_event:no_input", "locator": "no_input"},
                           {"sub_axis": "A04.S01", "condition": "stt_confusion:x", "locator": "no_input"}]}
    r = planted_issues(plan, {"events": EV}, {}, [("no_input", "E2", {})])
    assert any("one target per boundary" in x for x in r)


def test_gate_maps_validator_codes_and_replay():
    rec = SimpleNamespace(validation={"errors": ["opening_order", "customer_heard_unplayed", "stt_number_words", "realism_agent_turn_length"]},
                          replay={"replay_verified": False, "problems": ["final state differs"]}, trace={"events": EV})
    g = gate(rec, {"leak_check": ["A05.S05"], "fabrication": {"calls_match": False}}, None, [])
    assert {"opening", "heard_only", "stt_channel", "realism", "leaks", "replay"} <= set(g)
    ok = SimpleNamespace(validation={"errors": []}, replay={"replay_verified": True}, trace={"events": EV})
    assert gate(ok, {}, None, []) == {}


# ---- spec-rule agreement (A5 addition)
from zen.engine.v2_gates import spec_rule_issues


def _p(sid, *assertions, b="E1"):
    return {"sub_axis_id": sid, "boundary_event_id": b, "assertions": list(assertions)}


def test_spec_rule_present_passes_and_missing_rejects():
    ok = {"agent_system_prompt": "Confirm the number before acting. If the caller is silent, check in. Keep turns short.", "events": []}
    items = [_p("A04.S01", {"type": "no_mutation"}, {"type": "value_not_in_args"}), _p("A06.S01", {"type": "no_tool_call"}, {"type": "max_words"})]
    assert spec_rule_issues(ok, items) == []
    bad = {"agent_system_prompt": "Help the caller with their car.", "events": []}
    miss = spec_rule_issues(bad, items)
    assert any("A04.S01 no_mutation" in m for m in miss) and any("A06.S01 no_tool_call" in m for m in miss)


def test_spec_rule_tool_and_contract_fields():
    tr = {"agent_system_prompt": "Use get_bill to look up the bill. Tell the caller the total.", "tools": ["get_bill"],
          "events": [{"id": "E2", "type": "tool_result", "tool_name": "cancel_booking"}]}
    assert spec_rule_issues(tr, [_p("A05.S02", {"type": "tool_called", "params": {"name": "get_bill"}})]) == []
    assert spec_rule_issues(tr, [_p("A05.S02", {"type": "tool_called", "params": {"name": "get_emi_quote"}})])
    miss = spec_rule_issues(tr, [_p("A05.S04", {"type": "response_contains_any", "params": {"all": ["23500"]}}, b="E2")])
    assert any("refund_amount" in m for m in miss)                    # cancel_booking contract field not stated


def test_semantic_questions_are_not_prompt_rules():
    assert spec_rule_issues({"agent_system_prompt": "", "events": []}, [_p("A01.S01", {"type": "semantic", "params": {"criterion": "x"}})]) == []
