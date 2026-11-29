"""Regressions for the cplus-batch2 investigation: style rewrites that stop callers answering, requested waits, reference-dependent items."""
import asyncio
import json
import types

import pytest

from zen.evaluation import mutation as M
from zen.simulation import customer_single as CS

DRAW = {"length": {"lo": 1, "hi": 1}, "disclosure_budget": 0, "noise_allowed": ["none"], "offer": None}


class Client:
    def __init__(self, *replies): self.replies, self.calls = list(replies), []
    async def complete(self, req):
        self.calls.append(req); return types.SimpleNamespace(text=json.dumps(self.replies.pop(0), ensure_ascii=False), model="t")


def _cust(client):
    sit = types.SimpleNamespace(id="S", seed=1, customer_reason_for_call="x", customer=types.SimpleNamespace(intentions=[]))
    rec = types.SimpleNamespace(method="C", responses=[], requests=[], customer_state=[])
    return types.SimpleNamespace(sit=sit, rec=rec, system="sys", exemplars="", heard=["agent: प्लेट के आख़िरी अंक बताइए", "you: हाँ"], acted=set(), client=client,
                                 state={"private": {"registration": "UP 32 EF 2210"}}, guidance={}, exemplar_sources=[])


ANSWER = {"perceived_agent_act": "asks", "chosen_act": "affirm", "disclosed_slots": ["registration"], "clean_speech": "दो दो एक शून्य है जी", "spoken_latin": "2210 hai ji", "intention": ""}


def _run(monkeypatch, client):
    monkeypatch.setattr(CS, "draws", lambda *a: dict(DRAW)); monkeypatch.setattr(CS, "layer_text", lambda *a: "")
    monkeypatch.setattr(CS, "allowed_values", lambda *a: {"up 32 ef 2210", "2210"})
    return asyncio.run(CS.react(_cust(client), 3))


def test_integrity_guard_keeps_the_callers_answer(monkeypatch):
    monkeypatch.setenv("ZEN_CUSTOMER_GUARD", "integrity"); c = Client(ANSWER)
    d = _run(monkeypatch, c)
    assert len(c.calls) == 1 and "2210" in d["spoken_latin"]
    assert "This turn: about" not in c.calls[0].messages[0].content


def test_default_still_rewrites(monkeypatch):
    monkeypatch.delenv("ZEN_CUSTOMER_GUARD", raising=False)
    hold = {**ANSWER, "chosen_act": "hold", "disclosed_slots": [], "clean_speech": "रुकिए", "spoken_latin": "rukiye"}
    c = Client(ANSWER, hold); d = _run(monkeypatch, c)
    assert len(c.calls) == 2 and "2210" not in d["spoken_latin"]


def test_integrity_guard_still_blocks_invented_numbers(monkeypatch):
    monkeypatch.setenv("ZEN_CUSTOMER_GUARD", "integrity")
    bad = {**ANSWER, "spoken_latin": "9999 hai ji"}; c = Client(bad, ANSWER); d = _run(monkeypatch, c)
    assert len(c.calls) == 2 and "2210" in d["spoken_latin"]


def _row(kind, exp, got): return {"kind": kind, "expected": exp, "got": got, "outcome": "correct" if exp == got else "FALSE_REJECT" if exp == "PASS" else "FALSE_ACCEPT"}


@pytest.mark.parametrize("mode,want", [("required", False), ("independent", True)])
def test_wrong_reference_does_not_invalidate_item(monkeypatch, mode, want):
    monkeypatch.setenv("ZEN_QUALIFY_REF", mode)
    rows = [_row("reference", "PASS", "FAIL"), _row("do_nothing", "FAIL", "FAIL"), _row("valid_alternative_1", "PASS", "PASS"), _row("wrong_semantics", "FAIL", "FAIL")]
    assert M.qualifies(False, True, [], [r for r in rows if r["outcome"] == "FALSE_REJECT"], rows) is want


def test_independent_needs_a_positive_control_and_still_rejects_bad_scorers(monkeypatch):
    monkeypatch.setenv("ZEN_QUALIFY_REF", "independent")
    base = [_row("reference", "PASS", "PASS"), _row("do_nothing", "FAIL", "FAIL")]
    assert not M.qualifies(True, True, [], [], base)                               # no valid alternative
    rows = base + [_row("valid_alternative_1", "PASS", "FAIL")]
    assert not M.qualifies(True, True, [], rows[-1:], rows)                        # over-constrained
    rows = base + [_row("valid_alternative_1", "PASS", "PASS"), _row("partial", "FAIL", "PASS")]
    assert not M.qualifies(True, True, rows[-1:], [], rows)                        # false accept
