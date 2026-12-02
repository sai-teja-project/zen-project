"""Amendment 22 (owner 2026-12-01): deterministic scenario-graph validators, supported return types (LES-059), tool contract.
Fixtures: the REAL scenarios the slice reviewers rejected (synthetic authored metadata, no production text) in tests/gate_kats/slice_scenarios/."""
import copy
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "meta")); sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from zen.fixtures import meta_mocks as M
from zen.meta import authoring as A
from zen.meta import compiler as C
from zen.meta import validators as V
from zen.meta import world as W
from zen.meta.schemas import Scenario, ToolSpec

FIX = Path(__file__).parent / "slice_scenarios"


def real(name):
    return json.loads((FIX / f"{name}.json").read_text())


def problems(d):
    try: Scenario.model_validate(d); return []
    except ValueError as e: return str(e).split("Value error, ")[-1].split("; ")


# ---- the real rejected items -----------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("name,expect", [
    ("sc_svc_2_v2", ["a path serves exactly one outcome", "error branch e6 requires the failed step", "steps after the exit of O-DECLINED"]),   # reviewer: e2 on_error -> e6
    ("sc_svc_2_v2", ["the close step must come after the exit e6 of O-ESCALATED-SYSTEM"]),                                                   # reviewer: close not ordered after the transfer
    ("sc_svc_4", ["depends on commitment/confirm step(s) ['s4']", "the close step must come after the exit s5 of O-DECLINED"]),            # reviewer: callback exit after a commitment
    ("sc_svc_2_attempt1", ["the close step must come after the exit s6 of OC-ESCALATED"]),
    ("sc_svc_1_accepted", ["not a retry loop"]),                                                                                           # accepted by both reviewers, still not a retry loop
])
def test_the_real_rejected_scenarios_fail_the_new_validators(name, expect):
    got = " | ".join(problems(real(name)))
    for e in expect: assert e in got, (e, got)


# ---- each rule on the mock scenario ---------------------------------------------------------------------------------------------------
def _sc():
    return copy.deepcopy(M.scenarios()[0])


def _path(d, outcome):
    return next(p for p in d["paths"] if p["outcomes"] == [outcome])


def test_the_mock_scenarios_are_valid():
    for x in M.scenarios(): Scenario.model_validate(x)


@pytest.mark.parametrize("mutate,message", [
    (lambda d: d["paths"].append(copy.deepcopy(d["paths"][0])), "has 2 paths"),                                                   # one path per outcome
    (lambda d: _path(d, "OC-DEC").__setitem__("outcomes", ["OC-DEC", "OC-ESC"]), "serves exactly one outcome"),
    (lambda d: _path(d, "OC-RES")["steps"][1].__setitem__("requires", ["s5"]), "not an earlier step of this path"),               # requires only earlier steps
    (lambda d: (_path(d, "OC-DEC")["steps"][2].__setitem__("commitment", True), _path(d, "OC-DEC")["steps"][5].__setitem__("requires", ["s3"])),
     "depends on commitment/confirm"),                                                                                              # declined exit behind a commitment
    (lambda d: (_path(d, "OC-DEC")["steps"][1].__setitem__("kind", "confirm"), _path(d, "OC-DEC")["steps"][5].__setitem__("requires", ["s2"])),
     "depends on commitment/confirm"),
    (lambda d: _path(d, "OC-RES")["steps"][-1].__setitem__("requires", ["s3"]), "must come after the exit"),                      # close not after the exit
    (lambda d: _path(d, "OC-ESC")["steps"].pop(), "exactly one close step"),                                                       # a path must end
    (lambda d: (_path(d, "OC-RES")["steps"][6].__setitem__("on_error", "s8"), _path(d, "OC-RES")["steps"][7].__setitem__("requires", ["s7"])),
     "requires the failed step or later steps"),                                                                                    # error branch needing the step that failed
    (lambda d: _path(d, "OC-RES")["steps"][6].__setitem__("on_error", "s5"), "not a retry loop"),
    (lambda d: _path(d, "OC-RES")["steps"][2].__setitem__("on_error", "s2"), "not a retry loop"),
    (lambda d: _path(d, "OC-RES")["steps"][1].__setitem__("on_error", "s4"), "on_error belongs on a tool_call step"),
    (lambda d: d["outcomes"][0].__setitem__("agent_expected", "confirms the new date and the fee of 500"), "literal figure"),        # figures come from tools or records
])
def test_each_graph_rule_rejects_its_defect(mutate, message):
    d = _sc(); mutate(d)
    assert any(message in x for x in problems(d)), problems(d)


def test_a_forward_error_branch_that_does_not_need_the_failed_step_is_valid():
    d = _sc(); p = _path(d, "OC-RES")["steps"]
    p.insert(7, {"id": "s7b", "phase": "act", "kind": "handle_request", "requires": ["s5"], "off_policy_request": "unavailable_info"}); p[6]["on_error"] = "s7b"
    assert problems(d) == []


# ---- figures come from tool results (needs the tool specs) --------------------------------------------------------------------------
def test_compared_figures_must_be_returned_by_an_earlier_tool():
    tools = [ToolSpec.model_validate(t) for t in M.tools()]
    sc = Scenario.model_validate(M.scenarios()[1])               # SC-M2 compares original_estimate / revised_estimate from get_estimate
    assert V.figure_problems(sc, tools) == []
    d = copy.deepcopy(M.scenarios()[1]); _path(d, "OC-RES")["steps"][3]["compares"] = ["original_estimate", "invented_fee"]
    assert any("invented_fee" in x for x in V.figure_problems(Scenario.model_validate(d), tools))
    d = copy.deepcopy(M.scenarios()[1]); st = _path(d, "OC-RES")["steps"]; st[2], st[3] = st[3], dict(st[2])
    st[2]["requires"] = []; st[3]["requires"] = []
    assert A.layer_checks("scenarios", {**M.scenarios()[1], "prov": {"status": "mock"}}, {"tools": tools, "facts": {}}) == []


# ---- LES-059: unsupported return types ------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("kind", ["str", "YYYY-MM-DD", "boolean", "string, the ISO date", "sum", "text", "int|str", "[{item_id, amount}]", "list of objects"])
def test_unsupported_return_types_fail_tool_validation(kind):
    t = {**M.tools()[0], "returns": {"x": kind}}
    with pytest.raises(ValueError, match="unsupported return type"):
        ToolSpec.model_validate(t)


@pytest.mark.parametrize("kind", ["id", "ref", "date", "price", "amount", "int", "bool", "slots", "registration", "model", "enum:a|b", "enum:one"])
def test_supported_return_types_validate(kind):
    ToolSpec.model_validate({**M.tools()[0], "returns": {"x": kind}})


def test_the_author_is_told_the_allowed_types_and_amount_names():
    text = A.rules_text("tools")
    assert "EXACTLY one of: id, ref, date, price, amount, int, bool, slots, registration, model" in text and "named exactly one of the domain's figure ranges" in text


def test_amount_fields_must_use_a_domain_figure_range_name():
    t = {**M.tools()[0], "returns": {"fee": "amount", "repair_estimate": "amount"}, "prov": {"status": "mock"}}
    got = A.layer_checks("tools", t, {"figure_names": ["repair_estimate"], "facts": {}})
    assert got == [f"{t['name']}.fee: amount field must be named one of ['repair_estimate']"]


def test_the_world_refuses_a_type_it_cannot_generate_and_never_fills_a_placeholder():
    import random
    import datetime as dt
    from helpers import catalog
    cat = catalog()
    with pytest.raises(ValueError, match="unsupported return type"):
        W._value("str", "status", random.Random(1), {"domain": cat.domain, "call_date": dt.date(2026, 12, 7), "vehicle": {}, "model": None})
    bad = copy.deepcopy(M.tools()); bad[0]["returns"]["appointment_id"] = "text"
    tools = {t["name"]: ToolSpec.model_construct(**t) for t in bad}
    sc = cat.scenarios[0]
    from zen.meta.compiler import _merged_path
    with pytest.raises((ValueError, KeyError, TypeError, AttributeError)):
        W.build(sc, sc.paths[0], tools, cat.domain, __import__("helpers").packs()["hi-IN"], cat.templates[0], "OC-RES", 1, __import__("helpers").CALL_DATE)


def test_a_placeholder_in_the_records_is_a_compile_error():
    w = {"sandbox_state": {"job_card": {"job_card_id": "<job_card_id>"}}, "truth": {"tool_results": {"t": {"x": ["<amount>"]}}}}
    got = C.a_placeholders(w)
    assert any("sandbox_state.job_card.job_card_id" in x for x in got) and any("tool_results" in x for x in got)
    assert C.a_placeholders({"sandbox_state": {"a": "MH12 AB 1234"}, "truth": {}}) == []


# ---- owner 2026-12-01: approve_estimate_items records approvals AND declines ---------------------------------------------------------------------
def test_the_approve_tool_contract_requires_a_decision_per_item():
    import slice_author as S
    good = {"name": S.APPROVE, "params": [{"name": "item_id", "type": "ref"}, {"name": "decision", "type": "enum", "enum": ["approved", "declined"]}],
            "returns": {"decision": "enum:approved|declined", "job_card_id": "id"}}
    assert S.tool_contract_problems([good]) == []
    old = {"name": S.APPROVE, "params": [{"name": "item_ids", "type": "ref"}], "returns": {"approved_item_ids": "str"}}
    assert len(S.tool_contract_problems([old])) == 2
    assert S.tool_contract_problems([{"name": "get_bill", "params": [], "returns": {}}]) == []
    refs = " ".join(r for r, _ in S.plan("tools", Path("/nonexistent")))
    assert "approvals AND declines" in refs and "EACH additional-estimate item" in refs and S.SUPPORTED in refs
