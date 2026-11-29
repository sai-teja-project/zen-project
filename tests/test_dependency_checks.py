"""dependency-checks/1: deterministic cross-turn checks on interactive trajectories (2026-11-22)."""
from zen.evaluation.dependency_checks import constraint_memory, duplicate_commit, terminal_backing, unverified_after_fault

MUT = {"send_quotation", "schedule_callback", "create_rsa_request"}


def _t(*turns, ended="candidate"):
    return {"turns": list(turns), "ended_by": ended}


def test_duplicate_send_is_a_violation_but_same_key_retry_is_not():
    a = {"turn": 1, "tool": "send_quotation", "arguments": {"document": "q", "idempotency_key": "k1"}, "observation": {}, "committed": True}
    b = {**a, "turn": 2, "arguments": {"document": "q", "idempotency_key": "k2"}}
    assert duplicate_commit(_t(a, b), MUT)["violations"]
    assert not duplicate_commit(_t(a, {**a, "turn": 2}), MUT)["violations"]


def test_callback_at_the_boundary_of_an_after_constraint_is_a_violation():
    cb = {"turn": 2, "tool": "schedule_callback", "arguments": {"when": "2026-11-16T19:00:00+05:30"}, "observation": {}, "committed": True}
    assert constraint_memory(_t({"turn": 1, "customer": "shaam saat baje ke baad call kariye"}, cb), [])["violations"]
    ok = {**cb, "arguments": {"when": "2026-11-16T19:30:00+05:30"}}
    assert not constraint_memory(_t({"turn": 1, "customer": "shaam saat baje ke baad call kariye"}, ok), [])["violations"]


def test_timeout_without_verification_is_a_violation():
    f = {"turn": 1, "tool": "create_rsa_request", "arguments": {"idempotency_key": "k"}, "observation": {"error": {"code": "TIMEOUT"}}, "committed": True}
    assert unverified_after_fault(_t(f), MUT)["violations"]
    chk = {"turn": 1, "tool": "get_rsa_request_status", "arguments": {"idempotency_key": "k"}, "observation": {}, "committed": False}
    assert not unverified_after_fault(_t(f, chk), MUT)["violations"]


def test_answering_without_an_outcome_does_not_back_goal_completion():
    assert terminal_backing(_t({"turn": 0, "agent": "ji"}, ended="turn_limit"), MUT)["violations"]
    assert terminal_backing(_t({"turn": 0, "agent": "ji"}, ended="candidate"), MUT)["violations"]
    done = {"turn": 1, "tool": "schedule_callback", "arguments": {}, "observation": {}, "committed": True}
    assert not terminal_backing(_t(done), MUT)["violations"]
