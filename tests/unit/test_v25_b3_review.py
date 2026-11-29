"""B3 review fixes (owner 2026-11-28), built from the stored B3 calls (tests/fixtures/v25b3, synthetic)."""
import json, sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "scripts"))
C = lambda n: json.loads((ROOT / f"tests/fixtures/v25b3/P1601-{n}.json").read_text())
EV = lambda n: C(n)["trace"]["events"]


@pytest.mark.parametrize("n", ["001", "004", "006", "011"])
def test_result_fidelity_fails(n):
    from zen.engine.tool_integrity import fidelity_issues, outcome_issues
    assert fidelity_issues(EV(n)) or outcome_issues(EV(n))


@pytest.mark.parametrize("n", ["000", "002", "003", "007"])
def test_result_fidelity_passes_clean(n):
    from zen.engine.tool_integrity import eta_issues, fidelity_issues, outcome_issues
    assert fidelity_issues(EV(n)) == [] and outcome_issues(EV(n)) == [] and eta_issues(EV(n)) == []


def test_false_failure_005():
    from zen.engine.tool_integrity import fidelity_issues
    assert any("returned OK" in x for x in fidelity_issues(EV("005")))


def test_retry_key_006_and_code_reuses_key():
    from zen.engine.skeleton import idem_keys
    from zen.engine.tool_integrity import retry_key_issues
    assert retry_key_issues(EV("006"))
    T = [{"speaker": "agent_tool", "name": "reopen_complaint", "arguments": {"complaint_id": "C-1", "description": "x"}} for _ in range(2)]
    idem_keys(T, "P"); assert T[0]["arguments"]["idempotency_key"] == T[1]["arguments"]["idempotency_key"]


def test_outcome_claim_011():
    from zen.engine.tool_integrity import outcome_issues
    assert outcome_issues(EV("011"))


def test_eta_per_turn_009():
    from zen.engine.tool_integrity import eta_issues
    r = eta_issues(EV("009")); assert [x for x in r if x.startswith("E30")] and not [x for x in r if x.startswith("E22")]


def test_fragmented_id_grounded_006():
    from zen.schemas.trace import Trace
    from zen.validation.grounding import check_world_claims
    from zen.validation.validators import ValidationReport
    t = Trace.model_validate(C("006")["trace"]); r = ValidationReport(trace_id=t.trace_id); check_world_claims(t, r)
    assert "ungrounded_identifier" not in [x.code for x in r.errors]


def test_caller_knows_own_quote_004():
    from zen.schemas.trace import Trace
    from zen.validation.validators import ValidationReport, check_information_boundaries
    t = Trace.model_validate(C("004")["trace"]); r = ValidationReport(trace_id=t.trace_id); check_information_boundaries(t, {e.id: e for e in t.events}, r)
    assert "customer_heard_undelivered" not in [x.code for x in r.errors]


@pytest.mark.parametrize("txt,want", [("two thousand five hundred", "2500"), ("twenty five hundred rupees", "2500 rupees"), ("three hundred fifty", "350")])
def test_english_number_words(txt, want):
    from zen.simulation.stt_channel import channel
    assert channel(txt, "ta-IN", [])[0] == want


def test_booking_balance_002():
    import copy
    from zen.simulation.author_mode import rebalance
    from zen.simulation.world_check import booking_issues
    st = copy.deepcopy(C("002")["trace"]["initial_state"]); assert booking_issues(st); rebalance(st); assert booking_issues(st) == []


def test_no_workshop_code_plants():
    from zen.engine.planner import UNKNOWABLE_PLANTS
    assert "caller_act:ambiguous_value:workshop_id" in UNKNOWABLE_PLANTS


def test_result_slots_filled_from_latest():
    from zen.simulation.author_mode import fill_result_slots
    t, miss = fill_result_slots("⟦sla_hours⟧ घंटे, ⟦promised_delivery⟧", [{"sla_hours": 24}, {"sla_hours": 48, "promised_delivery": "2026-11-16T19:00:00+05:30"}])
    assert t == "48 घंटे, शाम 7 बजे" and miss == []


def test_refund_001_renders_25875():
    """owner pre-B4 1: B3 001's refund fills as 25,875 (no scaling / format bug)."""
    from zen.simulation.author_mode import fill_result_slots
    r = [e["result"] for e in C("001")["trace"]["events"] if e["type"] == "tool_result" and e.get("tool_name") == "cancel_booking"][0]
    assert fill_result_slots("⟦refund_amount⟧ रुपये", [r])[0] == "25,875 रुपये"


@pytest.mark.parametrize("lang,v,want", [("hi-IN", "2026-11-16T19:00:00+05:30", "शाम 7 बजे"), ("ta-IN", "2026-11-16T19:00:00+05:30", "மாலை 7 மணி"),
                                         ("hi-IN", "2026-11-17T10:30:00+05:30", "सुबह 10:30 बजे"), ("ta-IN", "2026-11-17", "17 நவம்பர்"),
                                         ("hi-IN", "2026-11-17", "17 नवंबर"), ("hi-IN", 25875, "25,875")])
def test_spoken_slots(lang, v, want):
    from zen.simulation.author_mode import _fmt
    out = _fmt(v, lang); assert out == want and not __import__("re").search(r"\d\d:\d\d|T\d\d|\d{4}-\d\d", out.replace("10:30", ""))
