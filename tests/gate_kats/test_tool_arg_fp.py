"""tool-args-dialogue/4 known-answer tests (GOLD-T1b, 2026-11-29). The traces are unedited copies of GOLD-T1 calls 007 and 011,
whose transfer_to_human summaries were flagged tool_arg_unsupported by gate false positives (a negated status, a Tamil roadside-stop
paraphrase of 'parked', a plural). LISTS.yaml is owner-only and untouched; these KATs live beside it."""
import json, sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src"))
K = Path(__file__).parent / "tool_arg_fp"


def _issues(name):
    from zen.schemas.trace import Trace
    from zen.validation.validators import ValidationReport, check_tool_args_dialogue
    t = Trace.model_validate(json.loads((K / name).read_text())); r = ValidationReport(trace_id=t.trace_id)
    check_tool_args_dialogue(t, r)
    return [i for i in r.errors if i.code == "tool_arg_unsupported"]


@pytest.mark.parametrize("name", ["P2001-007.trace.json", "P2001-011.trace.json"])
def test_known_false_positive_now_accepted(name):
    assert _issues(name) == []


def test_affirmed_status_still_rejected():
    from zen.validation.validators import free_text_issues
    ctx = '{"customer_id": "CUST-1"} caller: car not starting'
    assert any("dispatched" in x for x in free_text_issues("RSA van dispatched to the caller", ctx, ctx, "ta-IN", set()))
    assert not free_text_issues("no RSA request dispatched yet", ctx, ctx, "ta-IN", set())


def test_negated_status_helper():
    from zen.validation.validators import negated_status
    assert negated_status("tow not dispatched; caller safe", "dispatched")
    assert not negated_status("tow dispatched; caller not hurt", "dispatched")
