"""Known-answer tests from the first real v2 batch (owner, 2026-11-26)."""
import json
from pathlib import Path

import pytest

FIX = Path(__file__).resolve().parents[1] / "fixtures/v2"


def _locate(name, monkeypatch):
    for k, v in {"ZEN_PROFILE": "zen-v2", "ZEN_ANCHOR_MODE": "persistent", "ZEN_ANCHOR_FIX": "1", "ZEN_DOMAIN_CONTRACTS": "3", "ZEN_EVAL_CONTRACTS": "2"}.items():
        monkeypatch.setenv(k, v)
    from zen.evaluation import designed_items as DI
    from zen.evaluation.discovery import candidates
    from zen.schemas.trace import Trace
    d = json.loads((FIX / f"{name}.json").read_text()); t = Trace.model_validate(d["trace"])
    return d, DI.locate({"trace": d["trace"], "runtime_decisions": [], "ended_by": None}, t, candidates(t))


def test_p202_005_romanised_tamil_time_then_dated_callback(monkeypatch):
    # caller: "aama 6 mani okay" (romanised Tamil: '6 o'clock'), then schedule_callback(when=...): the temporal boundary exists
    _, loc = _locate("P202-005", monkeypatch)
    assert ("temporal_input_then_dated_call", "E29") in [(l, b) for l, b, _ in loc]


def test_p202_006_lookup_not_due_when_record_on_screen(monkeypatch):
    # the complaint (with its status) is already on the agent's screen, so get_complaint is not DUE (A05.S02 rule): no
    # invocation boundary -- and the planner must no longer plant 'gives_key' for A05.S02 in this archetype
    d, loc = _locate("P202-006", monkeypatch)
    assert not [b for l, b, _ in loc if l == "invocation_rule"]
    from zen.engine.exposure import build, due_possible
    assert not due_possible("get_complaint", d["plan"]["archetype"])
    assert not [x for x in build()["archetypes"][d["plan"]["archetype"]]["steps"] if x["sub_axis"] == "A05.S02"]


@pytest.mark.parametrize("text", ["aama 6 mani okay", "naalaikku varen", "adutha vaaram paakalam", "kal 3 baje"])
def test_roman_temporal_words(text):
    from zen.evaluation.applicability import ROMAN_TEMPORAL
    assert ROMAN_TEMPORAL.search(text)
