"""coverage-control/1: counts and first-failing-link routing."""
import json
from zen.engine.coverage_control import control, sample_calls, write_md


def _run(tmp_path, plans, accepted, calls):
    (tmp_path / "plans.json").write_text(json.dumps(plans)); (tmp_path / "ledger.json").write_text(json.dumps({"calls": accepted, "rejected": []}))
    (tmp_path / "calls").mkdir()
    for c in calls: (tmp_path / "calls" / f"{c['plan']['plan_id']}.json").write_text(json.dumps(c))
    return control(tmp_path)


def test_routes(tmp_path):
    p1 = {"plan_id": "P1", "archetype": "AUT-ARCH-ESTIMATE", "language": "hi-IN", "direction": "outbound",
          "conditions": [{"sub_axis": "A06.S01", "condition": "call_event:no_input"}, {"sub_axis": "A07.S03", "condition": "caller_act:temporal_expression"}]}
    call = {"plan": p1, "gates": {"planted": ["caller_act:temporal_expression (A07.S03): realised but no boundary"]}, "trace": {"events": []}}
    acc = [{"trace_id": "T1", "plan_id": "P1", "language": "hi-IN", "archetype": "AUT-ARCH-ESTIMATE", "assigned_boundaries": {"A06.S01": "E3"},
            "conditions": [{"sub_axis": "A06.S01", "condition": "call_event:no_input"}], "items": [{"sub_axis": "A06.S01", "boundary": "E3"}]}]
    c = _run(tmp_path, [p1], acc, [call])["rows"]
    assert c["A06.S01"]["realised"] == 1 and c["A06.S01"]["counted"] == 1 and c["A06.S01"]["route"] == "next batch"
    assert c["A07.S03"]["aimed"] == 1 and c["A07.S03"]["realised"] == 0 and c["A07.S03"]["route"] == "planner placement"
    assert (write_md(tmp_path)).read_text().startswith("# COVERAGE_CONTROL")
