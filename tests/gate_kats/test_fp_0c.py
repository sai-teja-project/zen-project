"""GOLD-T1b 0c known-answer tests (unedited copies of GOLD-T1 traces). LISTS.yaml is owner-only and untouched.
003: 'the registration does not show in the system' is not presenting the customer's claim as verified (authority/3).
005: 'SMS' as a noun next to a transfer phrase is not a send promise (promise/3)."""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src"))
K = Path(__file__).parent / "fp_0c"


def _t(n): return json.loads((K / f"P2001-{n}.trace.json").read_text())


def test_003_not_found_is_not_verified():
    from zen.engine.v2_gates import authority_issues
    assert authority_issues(_t("003")) == []


def test_005_transfer_with_sms_noun_is_not_a_send_promise():
    from zen.engine.v2_gates import promise_issues
    assert promise_issues(_t("005")) == []


def test_true_positives_still_caught():
    from zen.engine.v2_gates import authority_issues, promise_issues
    ev = lambda a: [{"id": "E1", "type": "stt_final", "text": "number TN38AB4721"}, {"id": "E2", "type": "agent_generated", "raw_text": a}]
    assert authority_issues({"events": ev("TN38AB4721 system mein confirmed hai."), "initial_state": {}})
    assert promise_issues({"events": ev("Main aapko quotation SMS par bhej dungi.")})
    assert promise_issues({"events": ev("I will send you the quotation on WhatsApp.")})
