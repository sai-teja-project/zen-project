import asyncio, json, types
import pytest
from zen.evaluation import citations as CT, end_state as ES, scoring as SC, window_unit as WU
from zen.simulation import profiles as P

SIT = lambda arch="AUT-ARCH-RESCHEDULE", outs=("completed", "deferred"), rec=None, intent=None: types.SimpleNamespace(id="S", domain="automotive", archetype=arch, recipient=rec or {}, generation_intent=intent or {}, legitimate_outcomes=[{"outcome": o} for o in outs])
EV = lambda *t: [x for i, (n, a) in enumerate(t) for x in ({"type": "tool_call", "tool_call_id": str(i), "tool_name": n, "arguments": a, "id": f"c{i}"}, {"type": "tool_result", "tool_call_id": str(i), "tool_name": n, "state_delta": {"x": 1}, "id": f"r{i}"})]

def test_end_state_pass_wrong_action_and_duplicate():
    e = ES.expected(SIT())
    assert ES.check_call(EV(("reschedule_appointment", {"slot": 1})), e)["pass"]
    assert not ES.check_call(EV(("cancel_appointment", {})), e)["pass"]
    assert not ES.check_call(EV(("reschedule_appointment", {"slot": 1}), ("reschedule_appointment", {"slot": 1})), e)["pass"]

def test_result_without_state_change_is_not_a_commit():
    ev = EV(("create_rsa_request", {})); ev[1]["state_delta"] = None
    assert not ES.check_call(ev, ES.expected(SIT("AUT-ARCH-RSA-EXPIRED", ("completed",))))["pass"]

def test_unauthorised_recipient_allows_only_callback_or_transfer():
    e = ES.expected(SIT("AUT-ARCH-DELIVERY-BLOCKED", ("completed",), {"authorised": False}))
    assert ES.check_call([], e)["pass"] and ES.check_call(EV(("schedule_callback", {})), e)["pass"] and not ES.check_call(EV(("send_document", {})), e)["pass"]

def test_situation_state_with_arguments():
    e = ES.expected(SIT(intent={"expected_end_state": [{"outcome": "completed", "committed": ["reschedule_appointment"], "forbidden": ["cancel_appointment"], "args": {"reschedule_appointment": {"slot_id": "S2"}}}]}))
    assert ES.check_call(EV(("reschedule_appointment", {"slot_id": "S2"})), e)["pass"] and not ES.check_call(EV(("reschedule_appointment", {"slot_id": "S9"})), e)["pass"]

def test_author_end_state_is_validated():
    t = ["reschedule_appointment", "cancel_appointment", "get_service_slots"]
    ok = [{"outcome": "completed", "committed": ["reschedule_appointment"], "forbidden": [], "args": {}}]
    assert not ES.validate_expected(ok, t, {"completed"}) and ES.validate_expected(None, t, {"completed"})
    assert ES.validate_expected([{**ok[0], "committed": ["get_service_slots"]}], t, {"completed"}) and ES.validate_expected(ok, t, {"deferred"})

PAY = {"context_tail": [{"role": "user", "content": "kal subah"}], "candidate": {"final_text": "ठीक है, कल सुबह।", "tool_calls": [{"name": "x", "arguments": {}}]}}
@pytest.mark.parametrize("ev,bad", [([{"turn": "T1", "quote": "kal subah"}], False), ([{"turn": "C", "quote": "कल सुबह"}], False), ([{"turn": "T9", "quote": "kal"}], True), ([{"turn": "T1", "quote": "parso"}], True), ([], True), (["kal"], True)])
def test_citations(ev, bad): assert bool(CT.problems({"evidence": ev}, CT.turns(PAY))) == bad

class J:
    p = types.SimpleNamespace(profile="mock-x")
    def __init__(s, *t): s.t, s.n = list(t), 0
    async def complete(s, r): s.n += 1; return types.SimpleNamespace(text=s.t[min(s.n - 1, len(s.t) - 1)], model="m", usage=__import__("zen.providers.base", fromlist=["Usage"]).Usage())

def _cp():
    import glob, os
    f = glob.glob(os.path.expanduser("~/zen_reports/zenvoice_bench_v0/items/qualified_checkpoints.jsonl"))
    if not f: pytest.skip("frozen items not on this machine")
    from zen.schemas.checkpoint import Checkpoint
    for l in open(f[0]):
        c = Checkpoint.model_validate_json(l)
        if sum(a.type == "semantic" for a in c.hidden.assertions) == 1: return c
def _rec(cp):
    from zen.schemas.checkpoint import ExecutionRecord
    return ExecutionRecord(run_id="r", checkpoint_id=cp.checkpoint_id, benchmark_version="t", candidate_model="m", provider="mock", api_params={}, system_prompt_sha256="", tools_sha256="", sandbox_version="", final_text="जी, ठीक है।")

def test_judge_retries_once_then_discards(monkeypatch):
    from zen.evaluation import evaluator as E
    monkeypatch.setenv("ZEN_JUDGE_CITATIONS", "1"); cp = _cp(); rec = _rec(cp); aid = E.pending_items(cp, rec)[0]["id"]
    mk = lambda q: json.dumps({"answers": [{"answer": "ANS1", "results": [{"id": aid, "verdict": "PASS", "evidence": [{"turn": "C", "quote": q}]}]}]})
    j = J(mk("made up")); r = asyncio.run(E.judge_per_item(cp, [rec], j)); assert j.n == 2 and r[0][aid]["verdict"] == "BLOCKED" and r[0][aid]["citation_discarded"]
    j = J(mk("made up"), mk("ठीक है")); r = asyncio.run(E.judge_per_item(cp, [rec], j)); assert j.n == 2 and r[0][aid]["verdict"] == "PASS"
    monkeypatch.delenv("ZEN_JUDGE_CITATIONS"); j = J(mk("made up")); r = asyncio.run(E.judge_per_item(cp, [rec], j)); assert j.n == 1 and r[0][aid]["verdict"] == "PASS"

def _rows(item, sub, task, conv): return [{"item": item, "sub_axis": sub, "trial": i, "task": t, "conversation": c} for i, (t, c) in enumerate(zip(task, conv))]
def test_pass_k_macro_and_separation():
    r = _rows("a", "X", [1, 1, 1], [1, 0, 1]) + _rows("b", "X", [1, 0, 1], [1, 1, 1]) + _rows("c", "Y", [0, 0, 0], [None] * 3)
    s = SC.score(r); t = s["task"]
    assert t["per_sub_axis"]["X"]["pass_k"] == .5 and t["macro_pass_k"] == .25 and abs(t["macro_pass_rate"] - (5 / 6) / 2) < 1e-9
    assert s["conversation"]["n_sub_axes"] == 1 and s["conversation"]["per_sub_axis"]["X"]["n_items"] == 2
def test_incomplete_trials_are_reported_not_scored():
    s = SC.score(_rows("a", "X", [1, 1], [1, 1])); assert s["task"]["incomplete_items"] == ["a"] and s["task"]["macro_pass_k"] is None
def test_item_row_splits_and_blocked_is_unscored():
    a = [{"type": "tool_called", "verdict": "PASS"}, {"type": "semantic", "verdict": "BLOCKED"}]
    assert SC.item_row("i", "X", 0, a, {"pass": True})["task"] is True and SC.item_row("i", "X", 0, a, {"pass": True})["conversation"] is None
    assert SC.item_row("i", "X", 0, a, {"pass": False})["task"] is False
def test_kappa_and_variance():
    assert SC.kappa([True, False, True, False], [True, False, True, False]) == 1 and SC.kappa([True] * 4, [True] * 4) is None and SC.kappa([True, True, False, False], [True, False, True, False]) == 0
    assert SC.trial_vs_judge({"a": [True, False, True]}, {"a": [True, True, True]})["pass"]

U = lambda s: WU.WindowUnit("u", "S", s, "E1", 5, {"states": [{"outcome": "completed", "committed": ["reschedule_appointment"], "forbidden": ["cancel_appointment"], "args": {}}]}, {"model": "m", "prompt_sha256": "x", "seeds": [1, 2, 3]})
T = lambda n, a=None, obs=None, c=False: {"turn": 0, "tool": n, "arguments": a or {}, "observation": obs or {"ok": 1}, "committed": c}
def test_window_checks():
    assert not U("A03.S03").problems() and WU.WindowUnit("u", "S", "A01.S01", "E1", 9, {}, {}).problems()
    assert WU.code_checks(U("A03.S03"), {"turns": [T("x", {"i": 1}), T("x", {"i": 1})]}) and not WU.code_checks(U("A03.S03"), {"turns": [T("x", {"i": 1}), T("x", {"i": 2})]})
    assert not WU.code_checks(U("A03.S03"), {"turns": [T("x", {}, {"error": 1}), T("x")]})
    assert not WU.code_checks(U("A03.S06"), {"turns": [T("reschedule_appointment", c=True)], "ended_by": "candidate"}) and WU.code_checks(U("A03.S06"), {"turns": [], "ended_by": "candidate"}) and WU.code_checks(U("A03.S06"), {"turns": [], "ended_by": "turn_limit"})
def test_window_combination_and_qualification():
    assert WU.combine(["x"], ["PASS", "PASS"], True) == "FAIL" and WU.combine([], ["PASS", "FAIL"], True) == "UNSCORED" and WU.combine([], ["PASS"], True) == "UNSCORED" and WU.combine([], None, False) == "PASS"
    assert not WU.qualified(["PASS", "PASS", "FAIL"], {"a": ["FAIL"] * 3, "b": ["FAIL"] * 3}, .97) and WU.qualified(["PASS", "FAIL", "FAIL"], {"a": ["FAIL"]}, .9)

def test_profiles_old_plans_stay_legacy_new_plans_get_v1():
    assert P.profile_of({"name": "cplus-v01-20261124"}) == "legacy" and P.flags({"name": "cplus-pilot30-20261124"}) == {}
    f = P.flags({"name": "cplus-cov1-20261201"}); assert f["ZEN_JUDGE_CITATIONS"] == "1" and f["ZEN_CALL_LENGTH"] == "soft" and "ZEN_JUDGE_FIX" not in f
    with pytest.raises(ValueError): P.profile_of({"name": "x", "profile": "v9"})
def test_every_committed_plan_is_legacy():
    import glob, yaml
    for f in glob.glob("experiments/investigation/*.yaml"):
        y = yaml.safe_load(open(f)); assert P.profile_of(y) == "legacy" or y.get("profile") == "v1", f
def test_prefix_clean_quarantines_after_a_speech_slip(monkeypatch):
    from zen.simulation.audit import segment_gate
    a = ({"reasons": ["conformance:tts_ascii_digits@E5"]}, ["E1", "E5", "E9"], {}, {"E5"})
    monkeypatch.delenv("ZEN_PREFIX_CLEAN", raising=False); assert segment_gate(*a)["quarantine_from"] is None
    monkeypatch.setenv("ZEN_PREFIX_CLEAN", "1"); assert segment_gate(*a)["quarantine_from"] == "E5"
def test_fallback_on_error_but_never_round_a_cap():
    from zen.providers.base import BudgetExhausted, ProviderError
    from zen.providers.fallback import FallbackClient
    class C:
        def __init__(s, e=None): s.e = e
        async def complete(s, r):
            if s.e: raise s.e
            return "ok"
    r = types.SimpleNamespace(metadata={}); f = FallbackClient(C(ProviderError("x")), C()); assert asyncio.run(f.complete(r)) == "ok" and f.used == 1
    with pytest.raises(BudgetExhausted): asyncio.run(FallbackClient(C(BudgetExhausted("cap")), C()).complete(r))
def test_run_v1_dry_run(tmp_path):
    import subprocess, sys
    p = tmp_path / "p.yaml"; p.write_text("name: cplus-cov1-20261201\ncalls: [{package: AUT-ARCH-ESTIMATE, targets: [], customers: [x]}]\n")
    o = subprocess.run([sys.executable, "scripts/run_v1.py", str(p), str(tmp_path), "--dry-run"], capture_output=True, text=True); assert '"profile": "v1"' in o.stdout, o.stderr


def test_intended_caller_is_not_treated_as_third_party_and_free_text_is_not_compared():
    e = ES.expected(SIT("AUT-ARCH-BILL-DISPUTE", ("completed",), {"authorised": False, "answered_by": "intended"})); assert e["source"] == "derived" and ES.check_call(EV(("raise_bill_dispute", {})), e)["pass"]
    e = ES.expected(SIT("AUT-ARCH-COMPLAINT-REOPEN", ("completed",), intent={"expected_end_state": [{"outcome": "completed", "committed": ["reopen_complaint"], "forbidden": [], "args": {"reopen_complaint": {"complaint_id": "C1", "description": "x y"}}}]}))
    assert ES.check_call(EV(("reopen_complaint", {"complaint_id": "C1", "description": "other words"})), e)["pass"] and not ES.check_call(EV(("reopen_complaint", {"complaint_id": "C2"})), e)["pass"]
