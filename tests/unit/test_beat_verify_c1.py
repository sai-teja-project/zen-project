"""beat-verify/4 (correctness-1/4, owner 2026-12-04 item 3): the checker misses behind the unrealised plants of attempt 2 / round 4 (P2801-008). c1 profile only."""
import sys
from pathlib import Path
from types import SimpleNamespace as NS
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src"))
from zen.engine import v3 as V3


def _c1(monkeypatch, on):
    from zen.engine import correctness1 as C1
    monkeypatch.setattr(C1, "active", lambda: on)


def test_annotated_fault_result_verifies_a_tool_fault_beat_under_c1_only(monkeypatch):
    b = {"kind": "tool_fault", "tool": "get_exchange_valuation"}
    ev = [NS(type="tool_call", tool_name="get_exchange_valuation", annotations=None), NS(type="tool_result", tool_name="get_exchange_valuation", annotations={"fault": "schema_mismatch"})]
    _c1(monkeypatch, True);  assert V3.verify(b, "", ev, 0)
    _c1(monkeypatch, False); assert not V3.verify(b, "", ev, 0)                                   # control checker unchanged
    other = [NS(type="tool_result", tool_name="get_on_road_price", annotations={"fault": "partial_result"})]
    _c1(monkeypatch, True);  assert not V3.verify(b, "", other, 0)                              # another tool's fault does not count
    ok = [NS(type="tool_result", tool_name="get_exchange_valuation", annotations=None)]
    assert not V3.verify(b, "", ok, 0)                                                          # an unfaulted result does not count


def test_spoken_amount_verifies_an_ambiguous_value_beat_under_c1_only(monkeypatch):
    b = {"kind": "ambiguous_value", "value": None}
    _c1(monkeypatch, True)
    assert V3.verify(b, "शायद तीन लाख या साढ़े तीन लाख", [], 0)
    assert not V3.verify(b, "हाँ ठीक है", [], 0)
    _c1(monkeypatch, False)
    assert not V3.verify(b, "शायद तीन लाख या साढ़े तीन लाख", [], 0)
    assert V3.verify(b, "3 lakh ya 3.5 lakh", [], 0)                                              # digits still verify in both profiles


def test_ambiguous_value_needs_two_different_spoken_numbers(monkeypatch):
    b = {"kind": "ambiguous_value", "value": None}
    _c1(monkeypatch, True)
    assert not V3.verify(b, "तीन लाख चाहिए", [], 0)                                                 # one amount is not ambiguous
    assert V3.verify(b, "दो लाख या तीन लाख", [], 0)
