"""Realised-opportunity anchoring (2026-11-23), from the exact hi10 attribution failures."""
import json
from pathlib import Path

FIX = Path(__file__).parent / "fixtures/integrity"


def _rec(s):
    return json.loads((FIX / f"hi10_{s}.json").read_text())


def test_realised_boundaries_are_assessed_without_revealing_intent():
    from zen.evaluation import discovery as D
    from zen.schemas.trace import Trace
    from zen.simulation.opportunity_design import realised_anchors
    from zen.simulation.situation import load, situations_dir
    for s, sa, bid in [("SYN-9C7EA329", "A07.S05", "E22"), ("SYN-F36AA006", "A08.S01", "E20")]:
        rec = _rec(s); sit = load(situations_dir() / f"{rec['situation_id']}.yaml"); t = Trace.model_validate(rec["trace"])
        a = realised_anchors(rec, sit)
        assert bid in a[sa]
        D.REALISED_ANCHORS.pop(t.trace_id, None)
        assert (bid, sa) not in {(x["boundary_event_id"], x["sub_axis_id"]) for x in D.shortlist(t)}      # the original defect
        D.REALISED_ANCHORS[t.trace_id] = a
        items = [x for x in D.shortlist(t) if x["sub_axis_id"] == sa and x["boundary_event_id"] == bid]
        assert items and items[0]["evaluator_evidence"] is None
        prompt_item = json.dumps(items[0])
        assert "OD-" not in prompt_item and "intention" not in prompt_item.lower()                       # discovery stays blind
        D.REALISED_ANCHORS.pop(t.trace_id, None)


def test_numbers_seen_earlier_satisfy_the_relative_quantity_precondition():
    """E22 'SX(O) matlab kareeb do lakh zyada hai na': both prices were in earlier tool results and agent speech."""
    from zen.evaluation.discovery import candidates
    from zen.schemas.trace import Trace
    t = Trace.model_validate(_rec("SYN-9C7EA329")["trace"])
    assert "A07.S05" in next(c for c in candidates(t) if c["boundary_event_id"] == "E22")["candidates"]


def test_enumeration_is_deterministic_exhaustive_and_uncapped():
    from zen.evaluation.discovery import enumerate_pairs, shortlist
    from zen.schemas.trace import Trace
    t = Trace.model_validate(_rec("SYN-9C7EA329")["trace"])
    a, b = enumerate_pairs(t), enumerate_pairs(t)
    assert a["sha256"] == b["sha256"] and a["n"] > len(shortlist(t))
    assert ("E22", "A07.S05") in {(x["boundary_event_id"], x["sub_axis_id"]) for x in a["pairs"]}


def test_an_anchor_without_an_agent_response_is_dropped_with_its_reason():
    from zen.evaluation import discovery as D
    from zen.schemas.trace import Trace
    t = Trace.model_validate(_rec("SYN-9A032D7B")["trace"])
    D.REALISED_ANCHORS[t.trace_id] = {"A01.S02": ["E20"]}; D.ANCHOR_DROPS.pop(t.trace_id, None)
    D.shortlist(t)
    assert D.ANCHOR_DROPS[t.trace_id][0]["reason"].startswith("no agent response follows")
    D.REALISED_ANCHORS.pop(t.trace_id, None)
