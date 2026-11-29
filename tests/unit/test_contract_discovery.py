"""discovery/2: contract-conditioned shortlist. Rare runtime events are always shortlisted; frequent triggers are capped
per call; shortlisting needs a supported contract and never by itself creates a checkpoint."""
from zen.evaluation.discovery import shortlist


def _cands():
    return [{"boundary_event_id": "E4", "index": 3, "candidates": [], "rollout_only": [],
             "triggers": ["spoken_reply_expected", "customer_code_mixed_input", "prior_customer_values"]},
            {"boundary_event_id": "E8", "index": 7, "candidates": [], "rollout_only": [],
             "triggers": ["spoken_reply_expected", "stt_error_in_current_input", "customer_code_mixed_input", "prior_customer_values"]},
            {"boundary_event_id": "E12", "index": 11, "candidates": [], "rollout_only": [],
             "triggers": ["spoken_reply_expected", "agent_interrupted_last_turn", "customer_code_mixed_input", "prior_customer_values"]},
            {"boundary_event_id": "E20", "index": 19, "candidates": [], "rollout_only": [],
             "triggers": ["spoken_reply_expected", "no_input_at_boundary", "prior_customer_values"]}]


def test_rare_events_always_shortlisted_with_contract_text():
    sl = {(x["boundary_event_id"], x["sub_axis_id"]): x for x in shortlist(None, _cands())}
    assert ("E8", "A04.S01") in sl and ("E12", "A06.S02") in sl and ("E20", "A06.S01") in sl
    assert sl[("E12", "A06.S02")]["contract_required"] and sl[("E12", "A06.S02")]["matched_triggers"] == ["agent_interrupted_last_turn"]


def test_frequent_triggers_capped_and_prefer_boundaries_with_rare_evidence():
    sl = shortlist(None, _cands())
    a04 = [x["boundary_event_id"] for x in sl if x["sub_axis_id"] == "A02.S04"]   # max_per_call 1
    a74 = [x["boundary_event_id"] for x in sl if x["sub_axis_id"] == "A07.S04"]   # max_per_call 2
    assert len(a04) == 1 and a04[0] in ("E8", "E12", "E20") and len(a74) == 2 and "E4" not in a74


def test_unsupported_and_no_rubric_contracts_never_shortlisted():
    ids = {x["sub_axis_id"] for x in shortlist(None, _cands())}
    assert not ids & {"A01.S03", "A03.S03", "A03.S06", "A10.S01"}   # multi-turn / undefined (contracts amended 2026-11-20)
