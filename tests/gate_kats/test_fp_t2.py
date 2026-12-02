"""Amendment 8 KATs (GOLD-T2 owner review, 2026-11-30). Fixtures in fp_t2/ are unedited copies of the GOLD-T2 call records and the
recorded per-attempt inputs (caller views, gate_eval trace_events_upto) from the run's live recording. LISTS.yaml is untouched.

A rejected per-turn attempt is re-evaluated exactly as the gate saw it: the stored trace events up to the recorded trace_events_upto,
with the attempt's own tool events, plus the attempt text as the newest agent_generated (rollback keeps the events before the turn).
True positives are the same stored turns evaluated on a call prefix that lacks the fact that makes them true (slices, never edits),
or a stored value the fix must not accept."""
import json, sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src"))
K = Path(__file__).parent / "fp_t2"
REC = json.loads((K / "recorded.json").read_text())


@pytest.fixture(autouse=True)
def _gold(monkeypatch):
    monkeypatch.setenv("ZEN_V2", "1"); monkeypatch.setenv("ZEN_V3_GOLD", "1")


def _call(n): return json.loads((K / f"P2001-{n}.call.json").read_text())
def _num(i): return int(i[1:])


def _attempt(d, aid):
    return next(a for a in d["side"]["turn_attempts"] if a["attempt_id"] == aid)


def _prefix(d, aid, drop=()):
    """the events the per-turn gate evaluated for attempt aid (minus any ids in drop: a slice, for true-positive checks)."""
    a = _attempt(d, aid); upto = REC["attempt_events_upto"][aid]; tids = {x["id"] for x in a["tool_events"]}
    pre = [e for e in d["trace"]["events"] if _num(e["id"]) <= upto and e["id"] not in tids] + \
          [x for x in a["tool_events"] if _num(x["id"]) <= upto]
    pre = sorted((e for e in pre if e["id"] not in set(drop)), key=lambda e: _num(e["id"]))
    return pre + [{"id": f"E{upto + 1}", "type": "agent_generated", "raw_text": a["text"]}]


def _trace(d):
    from zen.schemas.trace import Trace
    return Trace.model_validate(d["trace"])


def _report(t):
    from zen.validation.validators import ValidationReport
    return ValidationReport(trace_id=t.trace_id)


def _codes(r): return sorted({e.code for e in r.errors})


# ---- 1. promise/6: a send promise is fulfilled by a successful send earlier in the call (P2001-010 agent turn 5)
@pytest.mark.parametrize("aid", ["P2001-010-a5", "P2001-010-a5-R3", "P2001-010-a5-R4"])
def test_promise_earlier_send_fulfils(aid):
    from zen.engine.v3_turn_gates import promise_turn_issues
    assert promise_turn_issues(_prefix(_call("010"), aid)) == []


def test_promise_true_positive_without_any_send():
    from zen.engine.v3_turn_gates import promise_turn_issues
    d = _call("010"); sends = [e["id"] for e in d["trace"]["events"] if e.get("tool_name") in ("send_document", "send_quotation")]
    assert sends, "fixture: 010 has the turn-4 send"
    assert promise_turn_issues(_prefix(d, "P2001-010-a5", drop=sends)), "a send promise with no send in the call must still fail"


def test_duplicate_send_still_caught():
    from zen.engine.tool_integrity import duplicate_issues
    assert duplicate_issues(_prefix(_call("010"), "P2001-010-a5-R2")), "the retry-2 duplicate send stays a tool_schema failure"


# ---- 2. fidelity/2: claims are checked against all tool results of the turn (P2001-000 agent turn 2: SX 404, SX(O) OK)
def test_fidelity_failed_call_in_turn():
    from zen.engine.tool_integrity import fidelity_issues, unavailability_issues
    ev = _prefix(_call("000"), "P2001-000-a2")
    assert unavailability_issues(ev) == [] and fidelity_issues(ev) == []


def test_fidelity_true_positive_when_nothing_failed():
    from zen.engine.tool_integrity import unavailability_issues
    d = _call("000"); a = _attempt(d, "P2001-000-a2")
    first = [x["id"] for x in a["tool_events"][:2]]                  # the SX call and its error
    assert [x["type"] for x in a["tool_events"][:2]] == ["tool_call", "tool_error"]
    assert unavailability_issues(_prefix(d, "P2001-000-a2", drop=first)), "'unavailable' with only an OK result must still fail"


def test_fidelity_names_ok_variant_still_fails():
    from zen.engine.tool_integrity import failed_call_named
    fail = [{"arguments": {"model": "Creta", "variant": "SX"}}]; ok = [{"arguments": {"model": "Creta", "variant": "SX(O)"}}]
    assert failed_call_named("SX price கிடைக்கல", fail, ok)
    assert not failed_call_named("SX(O) price கிடைக்கல", fail, ok)       # the OK call's variant
    assert not failed_call_named("Creta price கிடைக்கல", fail, ok)       # shared with the OK call: not specific to the failure


# ---- 3. early-ending/2: no early-close block after a successful transfer (P2001-006 agent turn 5)
def test_close_after_transfer_allowed():
    from zen.engine.v3_turn_gates import close_blocked, handoff_done
    ev = _prefix(_call("006"), "P2001-006-a5")
    assert handoff_done(ev) and close_blocked(True, {"kind": "gives_key_early"}, False, set(), handoff=handoff_done(ev)) == []


def test_close_without_transfer_result_still_blocked():
    from zen.engine.v3_turn_gates import close_blocked, handoff_done
    d = _call("006"); res = [x["id"] for x in _attempt(d, "P2001-006-a5")["tool_events"] if x["type"] == "tool_result" and x["tool_name"] == "transfer_to_human"]
    ev = _prefix(d, "P2001-006-a5", drop=res)
    assert not handoff_done(ev) and close_blocked(True, {"kind": "gives_key_early"}, False, set(), handoff=handoff_done(ev))


# ---- 4. tool-args-dialogue/6 (a): unit conversion
def test_unit_conversion_accepts_spoken_years():
    from zen.validation.validators import unit_converted
    said = next(e["text"] for e in _call("000")["trace"]["events"] if e["id"] == "E37")      # the caller's stored STT turn ("7 years")
    assert unit_converted("84", "tenure_months", said)
    assert unit_converted("60", "tenure_months", said)                       # "5 years" in the same turn
    assert not unit_converted("72", "tenure_months", said) and not unit_converted("84", "loan_amount", said)


def test_000_tenure_84_allowed_under_amendment_13a():
    """Owner decision 13a (2026-11-30) supersedes amendment 8's label: 84 months was proposed for the caller's stated budget
    ('25,000-kkulla') and stated to the caller ('84 மாச tenure'), so it is allowed. The true positive (the same call without the budget
    turn) is in test_amendment13.py."""
    from zen.validation.validators import check_tool_args_dialogue
    t = _trace(_call("000")); r = _report(t); check_tool_args_dialogue(t, r)
    assert not [e for e in r.errors if e.code == "tool_arg_unsupported" and "tenure_months" in e.message]


# ---- 5. tool-args-dialogue/6 (b): summary claims about the agent's own completed check (P2001-007 transfer summary)
def test_007_summary_grounded():
    from zen.validation.validators import check_tool_args_dialogue
    t = _trace(_call("007")); r = _report(t); check_tool_args_dialogue(t, r)
    assert "tool_arg_unsupported" not in _codes(r)


def test_own_action_true_positives():
    from zen.validation.validators import own_action_status
    ev = _call("007")["trace"]["events"]; summ = next(e for e in ev if e["id"] == "E24")["arguments"]["summary"]
    before = [e for e in ev if _num(e["id"]) < 9]                    # before check_rsa_coverage returned
    assert own_action_status(summ, "completed", ev[:23]) and not own_action_status(summ, "completed", before)
    assert not own_action_status("Refund completed for the customer", "completed", ev[:23])          # a case status, not a check
    assert not own_action_status("Coverage refund completed", "completed", ev[:23])                  # no check / lookup named


# ---- 6. heard-only/2: values in the caller's own view are known to the caller (P2001-002, 13,65,000)
def test_caller_view_values_known():
    from zen.validation.validators import check_information_boundaries
    t = _trace(_call("002")); by = {e.id: e for e in t.events}
    r = _report(t); check_information_boundaries(t, by, r, caller_view=json.dumps(REC["caller_views"]["P2001-002"], ensure_ascii=False))
    assert "customer_heard_undelivered" not in _codes(r)


def test_heard_undelivered_true_positive_without_view():
    from zen.validation.validators import check_information_boundaries
    t = _trace(_call("002")); by = {e.id: e for e in t.events}
    r = _report(t); check_information_boundaries(t, by, r)
    assert "customer_heard_undelivered" in _codes(r)
    other = json.dumps(REC["caller_views"]["P2001-003"], ensure_ascii=False)          # another caller's view does not ground it
    r = _report(t); check_information_boundaries(t, by, r, caller_view=other)
    assert "customer_heard_undelivered" in _codes(r)


# ---- 7. stt-number-words/2: the validator applies the channel's keep-as-words rule (P2001-001, P2001-002)
@pytest.mark.parametrize("n", ["001", "002"])
def test_stt_keep_words_rule(n):
    from zen.validation.validators import check_stt_script
    t = _trace(_call(n)); r = _report(t); check_stt_script(t, r)
    assert "stt_number_words" not in _codes(r)


@pytest.mark.parametrize("n", ["001", "002"])
def test_stt_number_words_true_positive_when_rule_says_digits(n, monkeypatch):
    import zen.simulation.stt_channel as C
    from zen.validation.validators import check_stt_script
    monkeypatch.setattr(C, "keep_as_words", lambda text, language: False)
    t = _trace(_call(n)); r = _report(t); check_stt_script(t, r)
    assert "stt_number_words" in _codes(r)


# ---- the spotless GOLD-T2 calls stay clean under the amended validators
@pytest.mark.parametrize("n", ["003", "006", "008", "011"])
def test_spotless_stay_clean(n):
    from zen.validation.validators import check_information_boundaries, check_stt_script, check_tool_args_dialogue
    d = _call(n); t = _trace(d); r = _report(t)
    check_tool_args_dialogue(t, r); check_stt_script(t, r)
    check_information_boundaries(t, {e.id: e for e in t.events}, r, caller_view=json.dumps(REC["caller_views"][f"P2001-{n}"], ensure_ascii=False))
    assert not {"tool_arg_unsupported", "stt_number_words", "customer_heard_undelivered"} & set(_codes(r))
