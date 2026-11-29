"""B4 review gates (owner 2026-11-29), built from the stored B4 calls (tests/fixtures/v25b4, synthetic)."""
import json, sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src"))
EV = lambda n: json.loads((ROOT / f"tests/fixtures/v25b4/P1701-{n}.json").read_text())["trace"]["events"]


def test_field_fidelity_004():
    from zen.engine.tool_integrity import field_issues
    assert any("8,330" in x for x in field_issues(EV("004")))


@pytest.mark.parametrize("n", ["000", "002", "010"])
def test_false_unavailability(n):
    from zen.engine.tool_integrity import unavailability_issues
    assert unavailability_issues(EV(n))


def test_action_promise_007():
    from zen.engine.tool_integrity import action_promise_issues
    assert action_promise_issues(EV("007"))


@pytest.mark.parametrize("n", ["006", "011"])
def test_duplicate_mutation(n):
    from zen.engine.tool_integrity import duplicate_issues
    assert duplicate_issues(EV(n))


def test_agreed_args_and_arithmetic_008():
    from zen.engine.tool_integrity import agreed_arg_issues
    from zen.schemas.trace import Trace
    from zen.validation.validators import ValidationReport, check_tool_args_dialogue
    assert agreed_arg_issues(EV("008"))
    t = Trace.model_validate(json.loads((ROOT / "tests/fixtures/v25b4/P1701-008.json").read_text())["trace"])
    r = ValidationReport(trace_id=t.trace_id); check_tool_args_dialogue(t, r); assert r.errors == []      # loan 12,00,000 is derived


def test_clean_005_passes_all_new_gates():
    from zen.engine import tool_integrity as T
    ev = EV("005")
    assert not (T.field_issues(ev) or T.unavailability_issues(ev) or T.action_promise_issues(ev) or T.duplicate_issues(ev) or T.agreed_arg_issues(ev))
