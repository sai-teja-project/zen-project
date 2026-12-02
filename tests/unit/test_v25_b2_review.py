"""Phase B2 review fixes (owner 2026-11-28), built from the stored B2 calls (tests/fixtures/v25b2, synthetic)."""
import json, sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "scripts"))
C = lambda n: json.loads((ROOT / f"tests/fixtures/v25b2/P1501-{n}.json").read_text())


@pytest.mark.parametrize("n", ["000", "008", "010"])
def test_completeness_rejects_truncated(n):
    from zen.engine.tool_integrity import completeness_issues
    d = C(n); assert completeness_issues(d["trace"]["events"], d["plan"])


@pytest.mark.parametrize("n", ["001", "004", "005", "011"])
def test_completeness_accepts_closed_calls(n):
    from zen.engine.tool_integrity import completeness_issues
    d = C(n); assert completeness_issues(d["trace"]["events"], d["plan"]) == []


def test_continuation_rule_in_prompt():
    from zen.simulation.author_mode import SINGLE_SKELETON
    assert "KEEP WRITING" in SINGLE_SKELETON and "<end_call/>" in SINGLE_SKELETON


def test_dispute_line_004_passes():
    from zen.engine.tool_integrity import agreement_issues
    t = C("004")["trace"]; assert agreement_issues(t["events"], t["initial_state"], t["agent_system_prompt"]) == []


def test_time_mani_grounded_002():
    from zen.schemas.trace import Trace
    from zen.validation.grounding import check_time_claims
    from zen.validation.validators import ValidationReport
    t = Trace.model_validate(C("002")["trace"]); r = ValidationReport(trace_id=t.trace_id); check_time_claims(t, r)
    assert not [x for x in r.errors if x.code == "ungrounded_time"]


def test_expired_and_rupees_not_claims_007():
    from zen.schemas.trace import Trace
    from zen.validation.validators import ValidationReport, check_tool_args_dialogue
    t = Trace.model_validate(C("007")["trace"]); r = ValidationReport(trace_id=t.trace_id); check_tool_args_dialogue(t, r)
    assert r.errors == []


def test_promise_unbacked_002_fails_negated_000_passes():
    from zen.engine.v2_gates import promise_issues
    assert promise_issues(C("002")["trace"]) and promise_issues(C("000")["trace"]) == []


def test_eta_and_idempotency_009():
    from zen.engine.tool_integrity import eta_issues, idempotency_issues
    ev = C("009")["trace"]["events"]; assert eta_issues(ev) and idempotency_issues(ev)


def test_turn_order_006():
    from zen.engine.tool_integrity import order_issues
    assert order_issues(C("006")["trace"]["events"])


@pytest.mark.parametrize("txt,num", [("Dono saath mein lagwaun", False), ("gaadi ke saath liya tha", False), ("mere saath friend hai", False),
                                     ("ek saath do kaam", False), ("saath hazaar rupaye", True), ("saath km chali hai", True), ("nau baje aaunga", True)])
def test_number_homographs(txt, num):
    from zen.simulation.stt_channel import channel
    out = channel(txt, "hi-IN", [])[0]; assert (out != txt) == num


def test_id_masking_and_private_note():
    from zen.simulation.author_mode import mask_unheard_ids, private_fact_note
    m = mask_unheard_ids({"get_booking": {"arguments": {"booking_id": "BK-11"}}, "get_service_slots": {"arguments": {"workshop_id": "WS-18"}}},
                         "You are X.", '{"booking": "BK-11"}')
    assert m["get_booking"]["arguments"]["booking_id"].startswith("<") and m["get_service_slots"]["arguments"]["workshop_id"] == "WS-18"
    from zen.engine.tool_integrity import PRIVATE_LEX
    assert "child" in private_fact_note([list(PRIVATE_LEX)[0]])


def test_fault_plants_never_on_optional_tools():
    from zen.engine.ledger import V2Ledger
    from zen.engine.planner import OPTIONAL_TOOLS, plan_v2
    import tempfile
    led = V2Ledger(Path(tempfile.mkdtemp()) / "l.json")
    for p in plan_v2(led.coverage(), led.outcomes(), 30, 3, units_done=led.units_done(), pairs=led.pairs(), clean_share=led.clean_share()):
        assert not any(c["condition"].startswith("tool_fault:") and c["condition"][11:] in OPTIONAL_TOOLS for c in p["conditions"])


def test_world_signature_register():
    import v2_run as R
    assert any(7840 in x and 960 in x for x in R.load_world_sigs())


def test_authority_asking_to_confirm_is_not_a_claim():
    """owner 2026-11-28: P1401-004 asked the caller to confirm 9800 vs 7840; that is not presenting a claim as verified."""
    from zen.engine.v2_gates import authority_issues
    d = json.loads((ROOT / "tests/fixtures/v25b/P1401-004.json").read_text())
    assert authority_issues(d["trace"]) == []
    tr = {"initial_state": {}, "events": [{"type": "stt_final", "id": "E1", "text": "mera booking BK-9911 hai"},
                                          {"type": "agent_generated", "id": "E2", "raw_text": "जी, BK-9911 system में confirm है।"}]}
    assert authority_issues(tr)                                       # a statement still fails


# renamed in amendment 14 (2026-11-30); old name: test_planned_drop_passes_completeness
def test_planned_drop_exempts_only_when_the_drop_happened():
    """completeness/3 (amendment 14a): a planned drop passes only when the drop happened; a plan alone no longer exempts."""
    from zen.engine.tool_integrity import completeness_issues
    ev = [{"type": "agent_generated", "id": "E1", "raw_text": "namaste"}, {"type": "stt_final", "id": "E2", "text": "haan bataiye"}]
    assert completeness_issues(ev, {"conditions": []})
    assert completeness_issues(ev, {"conditions": [{"condition": "call_event:line_drop"}]})                 # planned, did not happen
    assert completeness_issues(ev, {"conditions": [], "storyline_ending": "line_drop"})
    assert completeness_issues(ev, {"conditions": [{"condition": "call_event:line_drop"}]}, ended_by="customer") == []   # the caller hung up
    dropped = ev + [{"type": "customer_state_update", "id": "E3", "annotations": {"hung_up": True}}]
    assert completeness_issues(dropped, {"conditions": []}) == []


def test_idempotency_keys_written_by_code():
    from zen.engine.skeleton import idem_keys
    turns = [{"speaker": "agent_tool", "name": "approve_estimate_items", "arguments": {"job_card_id": "JC-1", "item_ids": ["I-2"], "idempotency_key": "key"}}]
    idem_keys(turns, "P16-001")
    k = turns[0]["arguments"]["idempotency_key"]; assert k.startswith("idem-") and len(k) == 15
    from zen.engine.tool_integrity import idempotency_issues
    assert idempotency_issues([{"type": "tool_call", "id": "E1", "tool_name": "approve_estimate_items", "arguments": turns[0]["arguments"]}]) == []


def test_self_correction_rate():
    from zen.engine.storyline import self_correction
    share = sum(self_correction({"plan_id": f"P-{i}"}, "hi-IN")["allowed"] for i in range(1000)) / 1000
    assert 0.10 <= share <= 0.18


def test_diagnose_runs_inside_an_event_loop():
    """v2_run calls diagnose.report from its async main (B3: 'asyncio.run() cannot be called from a running event loop')."""
    import asyncio
    from zen.qa.diagnose import _run_async
    async def inner(): return 7
    async def outer(): return _run_async(inner())
    assert asyncio.run(outer()) == 7
