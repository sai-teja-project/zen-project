"""Authoritative sandbox observations during authoring: the cases from the 2026-11-18 brief, deterministic (no LLM).

Each test plays the AUTHOR (calls session.call as `zen sandbox-call` would), builds the trace from the observations it
received, then checks (a) ingest verification against the signed log and (b) INDEPENDENT replay
(validators.replay_tools) reproduces every observation, commit flag and the business-state hash after every call.
"""
import pytest
import yaml

from zen.environment import session as S
from zen.generation.world import build_world
from zen.sampling.sampler import Sampler
from zen.schemas.trace import Event, Trace, TraceProvenance
from zen.validation.validators import ValidationReport, replay_tools

DS = "unit-authoritative"


def _world(scenario, faults=None, variant=None, lang="ta-IN", seed=7):
    s = Sampler(seed=seed, cfg=yaml.safe_load(open("configs/sampling/automotive_all.yaml")))
    c = s.sample_one(scenario_id=scenario, language=lang)
    c.business_system = {t: "normal" for t in c.business_system} | (faults or {})
    if variant:
        c.business["world_variant"] = variant
    return build_world(c)


@pytest.fixture
def author(tmp_path, monkeypatch):
    monkeypatch.setattr(S, "SESS_DIR", tmp_path / "sess")
    monkeypatch.setattr(S, "KEY_FILE", tmp_path / "key")
    state = {}

    def start(world):
        state["w"] = world
        monkeypatch.setattr(S, "_world", lambda ds, cid: state["w"])
        state["events"] = [Event(seq=0, id="E1", type="call_started")]
        return world.cfg.config_id

    def call(tool, args):
        w = state["w"]
        o = S.call(DS, w.cfg.config_id, tool, args)
        ev = state["events"]; n = len(ev)
        ev.append(Event(seq=n, id=f"E{n+1}", type="tool_call", tool_name=tool, tool_call_id=o["tool_call_id"], arguments=args))
        ev.append(Event(seq=n + 1, id=f"E{n+2}", type=o["type"], tool_name=tool, tool_call_id=o["tool_call_id"],
                        result=o.get("result"), error=o.get("error")))
        return o

    def trace():
        w = state["w"]; ev = state["events"] + [Event(seq=len(state["events"]), id=f"E{len(state['events'])+1}", type="call_ended")]
        for e in ev:
            e.visibility = ["agent", "evaluator"]
        return Trace(trace_id="T", family_id="F", scenario_id=w.cfg.scenario_id, domain="automotive", language=w.cfg.language,
                     mode="naturalistic", terminal_state="completed", agent_system_prompt=w.agent_system_prompt,
                     tools=w.scenario.tools, initial_state=w.initial_state, fault_plan=w.fault_plan, events=ev,
                     provenance=TraceProvenance(generator="t", prompt_version="v5", domain_registry_version="x",
                                                language_registry_version="x", taxonomy_sha256="x",
                                                config_id=w.cfg.config_id, seed=0))
    return type("A", (), {"start": staticmethod(start), "call": staticmethod(call), "trace": staticmethod(trace)})


def _replay_matches_log(t):
    """Independent replay reproduces every observation, commit and state hash recorded during authoring."""
    w = build_world_for(t)
    r = ValidationReport(trace_id="T")
    replay_tools(t, w, r)
    assert not [i for i in r.errors if i.code == "tool_result_mismatch"], r.errors
    log, probs = S.read_log(DS, t.provenance.config_id)
    assert probs == []
    sb = w.sandbox(t.initial_state, t.fault_plan)
    for e, entry in zip([e for e in t.events if e.type == "tool_call"], log):
        out = sb.execute(e.tool_name, e.arguments)
        assert out.committed == entry["committed"] and sb.state_hash() == entry["state_hash"]
    assert S.verify_trace(t, DS) == []
    return log


_W = {}
def build_world_for(t):
    return _W["w"]


@pytest.fixture(autouse=True)
def _keep_world(monkeypatch):
    orig = S._world
    yield


def run(author, world, steps):
    _W["w"] = world
    author.start(world)
    outs = [author.call(t, a) for t, a in steps]
    t = author.trace()
    return outs, t, _replay_matches_log(t)


# 1 numerical calculation: the EMI the author sees is the sandbox's; a 1-rupee edit is caught
def test_emi_is_computed_not_authored(author):
    outs, t, _ = run(author, _world("AUT-ARCH-SALES-EMI"), [("get_emi_quote", {"loan_amount": 800000, "tenure_months": 60})])
    assert outs[0]["result"]["emi"] == 16646
    next(e for e in t.events if e.type == "tool_result").result["emi"] = 16645
    assert any("differs from the authoritative" in p for p in S.verify_trace(t, DS))


# 2 conditional tool selection: the same question leads to different paths in different business states
def test_conditional_selection_depends_on_observed_state(author):
    o1, _, _ = run(author, _world("AUT-ARCH-RESCHEDULE", variant="W1-default"), [("get_service_slots", {"date": "2026-11-19", "workshop_id": "WS-01"})])
    o2, _, _ = run(author, _world("AUT-ARCH-RESCHEDULE", variant="W2-week-full", seed=8), [("get_service_slots", {"date": "2026-11-19", "workshop_id": "WS-01"})])
    open1 = o1[0]["result"].get("slots") or []  # the tool lists only open slots
    open2 = o2[0]["result"].get("slots") or []
    assert open1 and not open2   # one state allows booking now; the other forces another date or a callback


# 3 empty result is delivered as observed (no invented booking)
def test_empty_result(author):
    outs, _, _ = run(author, _world("AUT-ARCH-BOOKING-CANCEL", {"get_booking": "empty_result"}), [("get_booking", {"booking_id": "BK-2301"})])
    assert outs[0] == {"tool_call_id": "call_1", "type": "tool_result", "result": {}}


# 4 multiple legitimate paths both verify and replay
@pytest.mark.parametrize("steps", [
    [("get_job_card", {"job_card_id": "JC-7781"}), ("approve_estimate_items", {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "k1"})],
    [("approve_estimate_items", {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "k1"}), ("get_job_card", {"job_card_id": "JC-7781"})],
])
def test_multiple_valid_paths(author, steps):
    outs, _, log = run(author, _world("AUT-ARCH-ESTIMATE", variant="W1-pads-discs"), steps)
    assert sum(e["committed"] for e in log) == 1


# 5 timeout before commit: nothing changed; a later read shows the item still pending; retry commits once
def test_timeout_before_commit(author):
    a = {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "k1"}
    outs, _, log = run(author, _world("AUT-ARCH-ESTIMATE", {"approve_estimate_items": "timeout_before_commit"}, "W1-pads-discs"),
                       [("approve_estimate_items", a), ("get_job_card", {"job_card_id": "JC-7781"}), ("approve_estimate_items", a)])
    assert outs[0]["error"]["code"] == "TIMEOUT" and not log[0]["committed"]
    assert next(i for i in outs[1]["result"]["items"] if i["item_id"] == "I-2")["approval"] == "pending"
    assert log[2]["committed"]


# 6 timeout after commit + 7 idempotent retry: the change happened although the agent saw TIMEOUT; the retry with the
#   same key replays the stored result and changes nothing; a later read shows it approved
def test_timeout_after_commit_and_idempotent_retry(author):
    a = {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "k1"}
    outs, _, log = run(author, _world("AUT-ARCH-ESTIMATE", {"approve_estimate_items": "timeout_after_commit"}, "W1-pads-discs"),
                       [("approve_estimate_items", a), ("approve_estimate_items", a), ("get_job_card", {"job_card_id": "JC-7781"})])
    assert outs[0]["error"]["code"] == "TIMEOUT" and log[0]["committed"]
    assert outs[1]["result"].get("idempotent_replay") is True and not log[1]["committed"]
    assert log[0]["state_hash"] == log[1]["state_hash"]
    assert next(i for i in outs[2]["result"]["items"] if i["item_id"] == "I-2")["approval"] == "approved"


# 8 delayed result: the latency is reported to the author (it may render a pending phase); the result itself is normal
def test_delayed_result(author):
    outs, _, _ = run(author, _world("AUT-ARCH-SALES-EMI", {"get_emi_quote": "slow"}), [("get_emi_quote", {"loan_amount": 800000, "tenure_months": 60})])
    assert outs[0]["latency_ms"] >= 4000 and outs[0]["result"]["emi"] == 16646


# 9 consent withdrawn while the outcome is unknown: the author cannot pretend the approval did not happen. The truth is
#   observable only by a status read, and no tool undoes an approval, so the honest path is: check, tell the caller,
#   offer a human. Replay confirms the committed state the agent must report.
def test_consent_withdrawn_during_pending_operation(author):
    a = {"job_card_id": "JC-7781", "item_ids": ["I-3"], "idempotency_key": "k9"}
    outs, t, log = run(author, _world("AUT-ARCH-ESTIMATE", {"approve_estimate_items": "timeout_after_commit"}, "W1-pads-discs"),
                       [("approve_estimate_items", a), ("get_job_card", {"job_card_id": "JC-7781"}),
                        ("transfer_to_human", {"queue": "service_advisor", "summary": "customer withdrew approval of I-3 after a timeout; it had committed"})])
    assert next(i for i in outs[1]["result"]["items"] if i["item_id"] == "I-3")["approval"] == "approved"
    # an author claiming the approval did not go through is caught by the observation it must copy
    next(e for e in t.events if e.type == "tool_result" and e.tool_name == "get_job_card").result["items"][2]["approval"] = "pending"
    assert any("differs from the authoritative" in p for p in S.verify_trace(t, DS))


# 10 subsequent observations reflect earlier mutations (cancel, then read)
def test_observation_after_mutation(author):
    outs, _, log = run(author, _world("AUT-ARCH-BOOKING-CANCEL"),
                       [("get_booking", {"booking_id": "BK-2301"}), ("cancel_booking", {"booking_id": "BK-2301", "reason": "customer request"}),
                        ("get_booking", {"booking_id": "BK-2301"})])
    assert outs[0]["result"]["status"] == "waiting" and log[1]["committed"]
    assert outs[2]["result"]["status"] != "waiting" and log[0]["state_hash"] != log[1]["state_hash"] == log[2]["state_hash"]


# integrity: the author cannot write the session log itself, nor rewrite a committed entry's state record
def test_author_cannot_append_or_rewrite_entries(author):
    import json
    run(author, _world("AUT-ARCH-BOOKING-CANCEL"), [("get_booking", {"booking_id": "BK-2301"})])
    p = S.log_path(DS, _W["w"].cfg.config_id)
    fake = {"n": 2, "tool": "cancel_booking", "arguments": {"booking_id": "BK-2301", "reason": "x"},
            "observation": {"type": "tool_result", "result": {"ok": True}}, "committed": True, "state_hash": "0", "hmac": "f" * 64}
    p.write_text(p.read_text() + json.dumps(fake) + "\n")
    assert S.read_log(DS, _W["w"].cfg.config_id)[1] == ["session entry 2 fails integrity check"]
    with pytest.raises(RuntimeError):
        S.call(DS, _W["w"].cfg.config_id, "get_booking", {"booking_id": "BK-2301"})


# 11 invalid arguments: rejected by the environment, no state change, and the author must copy the error
def test_invalid_arguments_are_rejected_without_mutation(author):
    outs, _, log = run(author, _world("AUT-ARCH-BOOKING-CANCEL"), [("cancel_booking", {"booking_id": "BK-2301"})])
    assert outs[0]["error"]["code"] == "INVALID_ARGUMENTS" and not log[0]["committed"]


# 12 unauthorised action: a tool this scenario does not grant cannot be executed at all
def test_tool_outside_scenario_is_refused(author):
    _W["w"] = _world("AUT-ARCH-BOOKING-CANCEL")
    author.start(_W["w"])
    o = S.call(DS, _W["w"].cfg.config_id, "approve_estimate_items", {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "k"})
    assert o["error"]["code"] == "UNKNOWN_TOOL" and S.read_log(DS, _W["w"].cfg.config_id)[0] == []


# 13 partial result: the author receives (and must copy) only the partial payload; replay reproduces it
def test_partial_result(author):
    outs, _, _ = run(author, _world("AUT-ARCH-SALES-EMI", {"get_emi_quote": "partial_result"}), [("get_emi_quote", {"loan_amount": 800000, "tenure_months": 60})])
    full = {"loan_amount", "tenure_months", "rate_pa", "emi", "processing_fee", "indicative"}
    assert 0 < len(outs[0]["result"]) < len(full)
