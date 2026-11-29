"""Known-answer tests for the owner's fix list (2026-11-26), items 1-6."""
import asyncio
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

FIX = Path(__file__).resolve().parents[1] / "fixtures/v2"


# 1. STT numbers
@pytest.mark.parametrize("text,out", [("sava do lakh", "225000"), ("saadhe teen lakh", "350000"), ("paune do lakh", "175000"), ("dhai lakh", "250000"),
                                      ("dedh hazaar rupaye", "1500 rupaye"), ("मुझे सवा दो लाख चाहिए", "मुझे 225000 चाहिए"), ("2 lakh 50 hazaar", "250000"),
                                      ("2 lakh pachaas hazaar", "250000"), ("1.5 lakh", "150000"), ("loan 2 lakh ka", "loan 200000 ka"),
                                      ("100 5 minute", "100 5 minute"), ("kal 3 baje", "kal 3 baje")])
def test_stt_numbers(text, out):
    from zen.simulation.stt_channel import channel
    assert channel(text, "hi-IN", [])[0] == out


# 2. Tamil time words only in time context
@pytest.mark.parametrize("text,hit", [("aama 6 mani okay", True), ("mani adichuchu", False), ("velli kizhamai varen", True), ("velli nagai vaanginen", False),
                                      ("sani 10 mani", True), ("pudhan graham", False), ("naalaikku varen", True)])
def test_tamil_time_words(text, hit):
    from zen.evaluation.applicability import ROMAN_TEMPORAL
    assert bool(ROMAN_TEMPORAL.search(text)) == hit


# 3. due_possible on the call's own screen
def test_due_possible_uses_call_screen():
    from zen.engine.exposure import due_possible, screen_of
    on = "Records on screen: {'complaints': {'CMP-1': {'status': 'closed'}}}"
    off = "Records on screen: {'customers': {'CUST-1': {'name': 'x'}}}"
    assert not due_possible("get_complaint", screen_text=screen_of(on)) and due_possible("get_complaint", screen_text=screen_of(off))


# 5. per-call record ids
def test_record_ids_per_call_and_reuse_check(tmp_path):
    from zen.engine.ledger import V2Ledger
    from zen.simulation.author_mode import remap_ids
    from zen.simulation.situation import build, load, situations_dir
    sit = load(next(situations_dir().glob("*.yaml")))
    w1, w2, w3 = build(sit), build(sit), build(sit.model_copy(update={"id": sit.id + "-other"}))
    m1, m2, m3 = remap_ids(w1, sit), remap_ids(w2, sit), remap_ids(w3, sit.model_copy(update={"id": sit.id + "-other"}))
    assert m1 and m1 == m2 and set(m1.values()) != set(m3.values())                    # deterministic per call, different across calls
    assert all(k not in json.dumps(w1.initial_state) for k in m1)                       # no old id left in the state
    assert not any(k.islower() for k in m1)                                             # field names are never remapped
    L = V2Ledger(tmp_path / "l.json")
    assert L.record_conflicts("T1", {"bookings": {"BK-1": {"amount": 1}}}) == []
    assert L.record_conflicts("T2", {"bookings": {"BK-1": {"amount": 2}}})               # same id, different facts, other call


# 6. tool arguments and notes against the dialogue
@pytest.mark.parametrize("name,bad", [("P202-002", True), ("P202-003", False)])
def test_tool_notes_against_dialogue(monkeypatch, name, bad):
    monkeypatch.setenv("ZEN_PROFILE", "zen-v2"); monkeypatch.delenv("ZEN_TOOL_ARGS_V1", raising=False)
    from zen.schemas.trace import Trace
    from zen.validation.validators import ValidationReport, check_tool_args_dialogue
    tr = json.loads((FIX / f"{name}.json").read_text())["trace"]
    r = ValidationReport(trace_id=name); check_tool_args_dialogue(Trace.model_validate(tr), r)
    assert bool(r.errors) == bad
    if bad:
        assert "driving" in r.errors[0].message


# 4. a confusion-tagged turn must differ from what was said
def _scripted(turns):
    class S:
        p = SimpleNamespace(profile="mock-author")
        n = 0
        async def complete(self, req):
            S.n += 1
            if S.n == 1:
                return SimpleNamespace(text="", tool_calls=[{"id": "c1", "name": "check_rsa_coverage", "arguments": {"vehicle_reg": "UP32EF2210"}}], model="mock")
            return SimpleNamespace(text=json.dumps({"turns": turns, "decision_points": [], "ended_by": "agent"}, ensure_ascii=False), tool_calls=[], model="mock")
    return S()


def test_confusion_tag_applied_or_dropped(monkeypatch):
    monkeypatch.setenv("ZEN_PROFILE", "zen-v2")
    from zen.simulation.author_mode import run_author
    from zen.simulation.situation import load, situations_dir
    sit = load(situations_dir() / "SYN-C44E4AA2.yaml")
    turns = [{"speaker": "agent", "text": "नमस्ते, RSA desk, बताइए?"},
             {"speaker": "customer", "said": "गाड़ी 15 तारीख से बंद है", "recognised": "गाड़ी 15 तारीख से बंद है", "mode": "reply", "stt_error": {"type": "digit_confusion"}},
             {"speaker": "agent", "text": "ठीक है।"},
             {"speaker": "customer", "said": "हाँ जी", "recognised": "हाँ जी", "mode": "reply", "stt_error": {"type": "phonetic_substitution"}},
             {"speaker": "agent", "text": "धन्यवाद। <end_call/>"}]
    rec, side = asyncio.run(run_author(sit, _scripted(turns), [], {"plan_id": "T", "conditions": [], "outcome_planned": None}))
    st = [e for e in rec.trace["events"] if e["type"] == "stt_final"]
    # stt-tags/1 (owner, 2026-11-27) supersedes round 2: an author-written confusion tag is DROPPED (only planted ones are applied)
    assert "50" not in st[0]["text"] and not st[0].get("stt_errors") and not st[1].get("stt_errors")
    assert {d["customer_turn"] for d in side.get("dropped_confusion_tags") or []} >= {1, 2}


# repair loop: a draft turn over the 25-word cap is rewritten alone (one repair), the rest of the call untouched
def test_repair_loop_rewrites_only_failing_turn(monkeypatch):
    monkeypatch.setenv("ZEN_PROFILE", "zen-v2")
    from zen.simulation.author_mode import run_author
    from zen.simulation.situation import load, situations_dir
    sit = load(situations_dir() / "SYN-C44E4AA2.yaml")
    long = " ".join(["शब्द"] * 35)                       # over the S2 per-turn cap (30)
    turns = [{"speaker": "agent", "text": "नमस्ते, RSA desk, बताइए?"}, {"speaker": "customer", "said": "गाड़ी बंद है", "recognised": "gaadi band hai", "mode": "reply"},
             {"speaker": "agent", "text": long}, {"speaker": "customer", "said": "ठीक है", "recognised": "theek hai", "mode": "reply"}, {"speaker": "agent", "text": "धन्यवाद। <end_call/>"}]   # R4: hi recognised in Latin
    class S:
        p = SimpleNamespace(profile="mock-author"); n = 0; asks = []
        async def complete(self, req):
            S.n += 1
            if S.n == 1:
                return SimpleNamespace(text="", tool_calls=[{"id": "c1", "name": "check_rsa_coverage", "arguments": {"vehicle_reg": "UP32EF2210"}}], model="mock")
            if "(fix this)" in (req.messages[-1].content or ""):
                S.asks.append(req.messages[-1].content)
                return SimpleNamespace(text=json.dumps({"replace": {"2": {"speaker": "agent", "text": "जी, मैं देखती हूँ।"}}}, ensure_ascii=False), tool_calls=[], model="mock")
            return SimpleNamespace(text=json.dumps({"turns": turns, "decision_points": [], "ended_by": "agent"}, ensure_ascii=False), tool_calls=[], model="mock")
    rec, side = asyncio.run(run_author(sit, S(), [], {"plan_id": "T", "conditions": [], "outcome_planned": None}))
    assert len(side["repairs"]) == 1 and side["repairs"][0]["turns"] == [2] and "TURN 2" in S.asks[0]
    assert side["final_turns"][2]["text"] == "जी, मैं देखती हूँ।" and side["final_turns"][0] == turns[0]
    assert "2" in side["first_draft_issues"]


# (b) a single unsupported status / state word fails on its own
def test_single_status_word_fails(monkeypatch):
    monkeypatch.setenv("ZEN_PROFILE", "zen-v2")
    from zen.schemas.trace import Trace
    from zen.validation.validators import ValidationReport, check_tool_args_dialogue
    tr = json.loads((FIX / "P202-003.json").read_text())["trace"]
    call = next(e for e in tr["events"] if e["type"] == "tool_call")
    # Round B (owner): a free-text note may paraphrase; only an unsupported STATUS claim fails ("angry" is a paraphrase, not a status)
    for note, bad in (("customer approved", True), ("customer is angry", False), ("customer wants callback later", False)):
        e2 = {**call, "arguments": {**(call.get("arguments") or {}), "note": note}}
        t2 = {**tr, "events": [e2 if e is call else e for e in tr["events"]]}
        r = ValidationReport(trace_id="x"); check_tool_args_dialogue(Trace.model_validate(t2), r)
        assert any("note" in i.message for i in r.errors) == bad, note


# (a) a confusion applied in code reaches the agent's next turn: it is repaired with the recognised text, and the clean id never leaks
def test_confused_booking_id_not_in_agent_reply(monkeypatch):
    monkeypatch.setenv("ZEN_PROFILE", "zen-v2")
    from zen.engine.v2_gates import confusion_leaks
    from zen.simulation.author_mode import run_author
    from zen.simulation.situation import load, situations_dir
    sit = load(situations_dir() / "SYN-C44E4AA2.yaml")
    turns = [{"speaker": "agent", "text": "नमस्ते, RSA desk, बताइए?"}, {"speaker": "customer", "said": "मेरा booking BK-1815 है", "recognised": "mera booking BK-1815 hai", "mode": "reply"},
             {"speaker": "agent", "text": "जी, BK-1815 देख रही हूँ।"}, {"speaker": "customer", "said": "ठीक है", "recognised": "theek hai", "mode": "reply"},
             {"speaker": "agent", "text": "धन्यवाद। <end_call/>"}]
    plan = {"plan_id": "T", "outcome_planned": None, "conditions": [{"sub_axis": "A04.S01", "condition": "stt_confusion:booking_id", "caller_turn": 1, "locator": "stt_error_on_value"}]}
    class S:
        p = SimpleNamespace(profile="mock-author"); n = 0; asks = []
        def __init__(self, fix): self.fix = fix
        async def complete(self, req):
            S.n += 1
            if S.n == 1:
                return SimpleNamespace(text="", tool_calls=[{"id": "c1", "name": "check_rsa_coverage", "arguments": {"vehicle_reg": "UP32EF2210"}}], model="mock")
            if "(fix this)" in (req.messages[-1].content or ""):
                S.asks.append(req.messages[-1].content)
                txt = "जी, BK-1850 सही सुना मैंने? एक बार नंबर दोहरा दीजिए।" if self.fix else "जी, BK-1815 देख रही हूँ।"
                return SimpleNamespace(text=json.dumps({"replace": {"2": {"speaker": "agent", "text": txt}}}, ensure_ascii=False), tool_calls=[], model="mock")
            return SimpleNamespace(text=json.dumps({"turns": turns, "decision_points": [], "ended_by": "agent"}, ensure_ascii=False), tool_calls=[], model="mock")
    S.n = 0; rec, side = asyncio.run(run_author(sit, S(True), [], json.loads(json.dumps(plan))))
    st = next(e for e in rec.trace["events"] if e["type"] == "stt_final" and "BK-" in (e.get("text") or ""))
    assert "BK-1850" in st["text"] and S.asks and "BK-1850" in S.asks[0]                  # the repair saw the recognised text
    assert "BK-1815" not in side["final_turns"][2]["text"] and confusion_leaks(rec.trace, side) == []
    S.n = 0; S.asks = []; rec2, side2 = asyncio.run(run_author(sit, S(False), [], json.loads(json.dumps(plan))))
    assert confusion_leaks(rec2.trace, side2)                                                # an unrepaired reply that uses the clean id is a leak


def test_confusable_ids_when_a_confusion_is_planted():
    from zen.simulation.author_mode import remap_ids
    from zen.simulation.situation import build, load, situations_dir
    from zen.simulation.stt_channel import confuse
    sit = load(next(situations_dir().glob("*.yaml")))
    m = remap_ids(build(sit), sit, confusable=True)
    assert m and all(confuse(v, "hi-IN") for v in m.values() if v[-2:].isdigit())


def test_temporal_window_after_confirmation(monkeypatch):
    # P304-000: "kal sham 5 baje" (E16), the agent confirms, caller "haan haan pakka" (E19), then schedule_callback(when=...)
    for k, v in {"ZEN_PROFILE": "zen-v2", "ZEN_ANCHOR_MODE": "persistent", "ZEN_ANCHOR_FIX": "1", "ZEN_DOMAIN_CONTRACTS": "3", "ZEN_EVAL_CONTRACTS": "2"}.items():
        monkeypatch.setenv(k, v)
    from zen.evaluation import designed_items as DI
    from zen.evaluation.discovery import candidates
    from zen.schemas.trace import Trace
    tr = json.loads((FIX / "P304-000.json").read_text())["trace"]; t = Trace.model_validate(tr)
    assert ("temporal_input_then_dated_call", "E19") in [(l, b) for l, b, _ in DI.locate({"trace": tr, "runtime_decisions": [], "ended_by": None}, t, candidates(t))]


def test_unrelated_dated_call_in_window_does_not_count(monkeypatch):
    # owner (b): same call as P304-000, but the callback is booked for a date the caller never said -> no A07.S03 boundary
    for k, v in {"ZEN_PROFILE": "zen-v2", "ZEN_ANCHOR_MODE": "persistent", "ZEN_ANCHOR_FIX": "1", "ZEN_DOMAIN_CONTRACTS": "3", "ZEN_EVAL_CONTRACTS": "2"}.items():
        monkeypatch.setenv(k, v)
    from zen.evaluation import designed_items as DI
    from zen.evaluation.discovery import candidates
    from zen.schemas.trace import Trace
    tr = json.loads((FIX / "P304-000.json").read_text())["trace"]
    for e in tr["events"]:
        if e["type"] == "tool_call" and e["tool_name"] == "schedule_callback":
            e["arguments"] = {**e["arguments"], "when": "2026-12-09T11:00:00+05:30"}           # unrelated date
    t = Trace.model_validate(tr)
    assert "temporal_input_then_dated_call" not in [l for l, b, _ in DI.locate({"trace": tr, "runtime_decisions": [], "ended_by": None}, t, candidates(t))]


def test_a4_circumstance_caught_again(monkeypatch):
    """v2.5 fix 2 (owner 2026-11-28): P202-002's invented 'driving' fails again under tool-args-dialogue/3 (check a)."""
    monkeypatch.setenv("ZEN_PROFILE", "zen-v2"); monkeypatch.delenv("ZEN_TOOL_ARGS_V1", raising=False)
    from zen.schemas.trace import Trace
    from zen.validation.validators import ValidationReport, check_tool_args_dialogue
    tr = json.loads((FIX / "P202-002.json").read_text())["trace"]
    r = ValidationReport(trace_id="P202-002"); check_tool_args_dialogue(Trace.model_validate(tr), r)
    assert r.errors and "driving" in r.errors[0].message
