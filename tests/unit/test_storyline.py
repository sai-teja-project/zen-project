"""storyline/1 known answers (owner-approved design, 2026-11-27)."""
import asyncio
from types import SimpleNamespace

from zen.engine import storyline as SL

PLAN = {"plan_id": "T1", "language": "hi-IN", "direction": "inbound",
        "conditions": [{"condition": "stt_confusion:booking_id", "sub_axis": "A04.S01", "caller_turn": 2},
                       {"condition": "tool_fault:get_booking", "sub_axis": "A04.S03", "fault_type": "timeout_before_commit", "caller_turn": 3},
                       {"condition": "call_event:barge_in", "sub_axis": "A06.S02", "caller_turn": 4}]}


def test_code_fallback_maps_every_plant_and_validates():
    sl = SL.code_storyline(PLAN)
    assert SL.validate(sl, PLAN) == []
    kinds = [s["kind"] for s in sl["steps"]]
    assert kinds.index("value_in_fragments") < kinds.index("stt_confusion") and "tool_fault" in kinds and "barge_in" in kinds


def test_validate_rejects_missing_plant_and_bad_reference():
    bad = {"steps": [{"k": 1, "kind": "stt_confusion", "plant": "stt_confusion:booking_id", "on": {"step": 1}}]}
    errs = SL.validate(bad, PLAN)
    assert any("EARLIER" in e for e in errs) and any("tool_fault:get_booking" in e for e in errs)


def test_planner_failure_falls_back_to_code():
    class C:
        async def complete(self, req): return SimpleNamespace(text="not json")
    sl = asyncio.run(SL.make(PLAN, SimpleNamespace(id="S"), C()))
    assert sl["source"] == "code_fallback" and SL.validate(sl, PLAN) == []


def test_bind_flattens_fragments_drops_recognition_and_binds_marked_turn():
    sl = SL.code_storyline(PLAN); vstep = next(s["k"] for s in sl["steps"] if s["kind"] == "value_in_fragments")
    turns = [{"speaker": "agent", "text": "नमस्ते"}, {"speaker": "customer", "said": "booking ka hai", "recognised": "x"},
             {"speaker": "agent", "text": "number?"}, {"speaker": "customer", "fragments": ["BK-18", "15"], "step": vstep, "stt_error": {"t": 1}}]
    plan = {**PLAN, "conditions": [dict(c) for c in PLAN["conditions"]]}
    b = SL.bind(turns, plan, sl)
    assert turns[3]["said"] == "BK-18 ... 15" and "recognised" not in turns[1] and "stt_error" not in turns[3]
    assert next(c for c in plan["conditions"] if c["condition"].startswith("stt_confusion"))["caller_turn"] == 2
    assert b["bound"]["stt_confusion:booking_id"]["customer_turn"] == 2


def test_block_has_no_exact_lines_and_forbids_recognised():
    txt = SL.block(SL.code_storyline(PLAN), "hi-IN")
    assert "Do NOT write \"recognised\"" in txt and "STORYLINE" in txt and "«" not in txt
