"""GOLD-T1b FINAL KATs (unedited trace copies; LISTS.yaml untouched).
s2-batch/1: in v3 GOLD runs S2 turn length is a batch metric (warning), never a per-call error (P2001-002); v2 runs unchanged.
P2001-005: 'aaru manikku' (six o'clock, romanised Tamil) grounds the agent's 6 o'clock (hour-words/3); the handover summary's
'upset' paraphrases a complaint the caller voiced (tool-args-dialogue/5)."""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src"))
K = Path(__file__).parent / "fp_final"


def _t(n):
    from zen.schemas.trace import Trace
    return Trace.model_validate(json.loads((K / f"P2001-{n}.trace.json").read_text()))


def _r(t):
    from zen.validation.validators import ValidationReport
    return ValidationReport(trace_id=t.trace_id)


def _codes(xs): return [getattr(x, "code", x) for x in xs]


def test_s2_is_batch_only_in_gold(monkeypatch):
    from zen.validation.validators import check_realism
    t = _t("002")
    monkeypatch.setenv("ZEN_V3_GOLD", "1"); r = _r(t); check_realism(t, r)
    assert "realism_agent_turn_length" not in _codes(r.errors) and "realism_agent_turn_length" in _codes(r.warnings)
    monkeypatch.delenv("ZEN_V3_GOLD"); r = _r(t); check_realism(t, r)
    assert "realism_agent_turn_length" in _codes(r.errors)


def test_005_time_and_summary_now_grounded():
    from zen.validation.grounding import check_time_claims
    from zen.validation.validators import check_tool_args_dialogue
    t = _t("005"); r = _r(t); check_time_claims(t, r); check_tool_args_dialogue(t, r)
    assert not {"ungrounded_time", "tool_arg_unsupported"} & set(_codes(r.errors))


def test_true_positives_still_caught():
    from zen.validation.grounding import _hours_visible
    assert 6 in _hours_visible("aaru manikku mela free") and 6 not in _hours_visible("aaru vaaram aachu")
    from zen.validation.validators import STATUS_GROUND
    import re
    assert not re.search(STATUS_GROUND["upset"], "சரி சார், booking number BK-2626")
