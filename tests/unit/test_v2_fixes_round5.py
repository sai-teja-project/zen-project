"""Known answers, round 5 (owner, 2026-11-27): code inserts every planted-boundary tool event; confusion exact; barge lines."""
import re

from zen.engine import planted_lines as PL

ST = {"context": {"now": "2026-11-16T11:15:00+05:30"}, "customers": {"CUST-1597": {"name": "x"}},
      "bookings": {"BK-1815": {"customer_id": "CUST-1597"}},
      "job_cards": {"JC-7781": {"lines": [{"line_id": "L1", "amount": 500}]}}}


def test_fault_calls_are_written_by_the_author_not_inserted():
    # superseded by planted-lines/7 (owner, 2026-11-27): a planned fault attaches to the author's own call of that tool; code never
    # inserts it. fault_call() still builds record-based arguments (used for feasibility only).
    for tool, keys in (("send_document", {"reference", "document", "channel"}), ("transfer_to_human", {"queue", "summary"}),
                       ("cancel_booking", {"booking_id", "reason"}), ("raise_bill_dispute", {"job_card_id", "line_ids", "description"})):
        plan = {"conditions": [{"condition": f"tool_fault:{tool}", "caller_turn": 4}]}
        assert PL.lines(plan, "hi-IN", {}, ST) == {}
        ref = PL.fault_call(tool, {}, ST)
        assert ref and set(ref["arguments"]) >= keys, (tool, ref)

def test_gives_rows_insert_the_due_lookup():
    pc = {"get_booking": {"arguments": {"booking_id": "BK-1815"}, "returns": {}}}
    for cond in ("caller_act:gives_key", "caller_act:gives_arguments"):
        pl = PL.lines({"conditions": [{"condition": cond, "caller_turn": 2, "tool": "get_booking"}]}, "ta-IN", pc, ST)
        assert pl[2]["insert_call"] == {"name": "get_booking", "arguments": {"booking_id": "BK-1815"}} and "BK-1815" in pl[2]["critical"]


def test_barge_lines_carry_no_number():
    from zen.simulation.stt_channel import channel
    for lang in ("hi-IN", "ta-IN"):
        b = PL.T[lang]["barge"]
        assert not re.search(r"\d", channel(b, lang, [])[0]), (lang, channel(b, lang, [])[0])   # P507-023/025: "एक मिनट" -> "1 मिनट"


def test_planner_spacing_all_condition_types():
    from zen.engine.planner import plan_v2, v2_targets
    gap = v2_targets()["planting"]["min_turn_gap"]
    for seed in (601, 602):
        for p in plan_v2({"items": {}}, {}, 40, seed):
            ts = sorted(c["caller_turn"] for c in p["conditions"])
            assert all(b - a >= gap for a, b in zip(ts, ts[1:])), p["conditions"]


def test_prompt_rules_and_repairs():
    from zen.simulation import author_mode as AM
    assert AM.MAX_REPAIRS == 2
    blk = AM.precomp_block({"x": {}}, "hi-IN")
    assert "median about 19 words" in blk and "never state a time, date or deadline" in blk
    assert not any(re.search(r"बजे|மணி", x) for x in AM.EXAMPLE_TURNS["hi-IN"] + AM.EXAMPLE_TURNS["ta-IN"])


def test_planted_turn_counts_silent_turns(monkeypatch):
    # P507-003: a silent caller turn (no_input event, no customer_speech) comes before the temporal plant; counting only
    # customer_speech shifted the planted turn and rejected a realised condition
    import json
    from pathlib import Path
    for k, v in {"ZEN_PROFILE": "zen-v2-single", "ZEN_ANCHOR_MODE": "persistent", "ZEN_ANCHOR_FIX": "1", "ZEN_DOMAIN_CONTRACTS": "3", "ZEN_EVAL_CONTRACTS": "2"}.items():
        monkeypatch.setenv(k, v)
    from zen.engine.v2_gates import planted_issues
    from zen.evaluation import designed_items as DI
    from zen.evaluation.discovery import candidates
    from zen.schemas.trace import Trace
    d = json.loads((Path(__file__).resolve().parents[1] / "fixtures/v2/P507-003.json").read_text()); t = Trace.model_validate(d["trace"])
    loc = DI.locate({"trace": d["trace"], "runtime_decisions": [], "ended_by": None}, t, candidates(t))
    assert any(e["type"] == "no_input" for e in d["trace"]["events"])
    assert not [x for x in planted_issues(d["plan"], d["trace"], d["side"], loc) if "temporal" in x]
