"""Tests for the 2026-11-17 additions: prospective grounding, prod-style interface, register retrieval, delivery rule."""
from zen.checkpoints.interface import CONVOZEN_VERSION, PROD_INAUDIBLE, PROD_NO_INPUT, render
from zen.schemas.trace import Event, Trace, TraceProvenance
from zen.validation.grounding import _hours_visible, check_time_claims, check_world_claims, weekday_lexicon
from zen.validation.validators import ValidationReport


def _t(events, lang="mr-IN", prompt="Current date and time: 2026-11-16T10:00:00+05:30 (Monday). Appointment 2026-11-17 10:00-11:00"):
    evs = [Event(seq=i, **e) for i, e in enumerate(events)]
    return Trace(trace_id="T", family_id="F", scenario_id="AUT-ARCH-RESCHEDULE", domain="automotive", language=lang,
                 mode="naturalistic", terminal_state="completed", agent_system_prompt=prompt, tools=[], initial_state={}, events=evs,
                 provenance=TraceProvenance(generator="test", prompt_version="x", domain_registry_version="x",
                                            language_registry_version="x", taxonomy_sha256="x", config_id="C", seed=0))


def test_weekday_from_hidden_state_is_rejected():
    t = _t([{"id": "E1", "type": "call_started"},
            {"id": "E2", "type": "agent_generated", "raw_text": "गुरुवार दुपारी जागा आहे"}])
    r = ValidationReport("T"); check_world_claims(t, r)
    assert [i.code for i in r.errors] == ["ungrounded_weekday"]


def test_weekday_grounded_by_tool_result_date():
    t = _t([{"id": "E1", "type": "call_started"},
            {"id": "E2", "type": "tool_call", "tool_name": "get_service_slots", "tool_call_id": "c1", "arguments": {"date": "2026-11-19"}},
            {"id": "E3", "type": "tool_result", "tool_name": "get_service_slots", "tool_call_id": "c1", "result": {"slots": []}},
            {"id": "E4", "type": "agent_generated", "raw_text": "गुरुवारी जागा नाही"}])
    r = ValidationReport("T"); check_world_claims(t, r)
    assert not r.errors


def test_spoken_id_grounds_formatted_id():
    t = _t([{"id": "E1", "type": "call_started"},
            {"id": "E2", "type": "customer_speech", "reference_text": "BK 2301"},
            {"id": "E3", "type": "stt_final", "text": "BK 2301", "source_event_id": "E2"},
            {"id": "E4", "type": "tool_call", "tool_name": "get_booking", "tool_call_id": "c1", "arguments": {"booking_id": "BK-2301"}}])
    r = ValidationReport("T"); check_world_claims(t, r)
    assert not r.errors


def test_superseded_delivery_time_is_stale():
    prompt = "Records: {'promised_delivery': '2026-11-16T18:00:00+05:30'}"
    t = _t([{"id": "E1", "type": "call_started"},
            {"id": "E2", "type": "tool_call", "tool_name": "approve_estimate_items", "tool_call_id": "c1", "arguments": {}},
            {"id": "E3", "type": "tool_result", "tool_name": "approve_estimate_items", "tool_call_id": "c1",
             "result": {"promised_delivery": "2026-11-16T19:00:00+05:30"}},
            {"id": "E4", "type": "agent_generated", "raw_text": "गाड़ी शाम 6 बजे तक ready होगी"}], lang="hi-IN", prompt=prompt)
    r = ValidationReport("T"); check_time_claims(t, r)
    assert [i.code for i in r.errors] == ["stale_time_claim"]


def test_hour_words_and_dayparts():
    assert {1, 13} <= _hours_visible("ഉച്ചയ്ക്ക് ഒന്ന് മണിക്ക്")
    assert 7 in _hours_visible("ஏழு மணிக்கு")
    assert 48 not in _hours_visible("48 மணி நேரம்")  # duration, not a clock time


def test_weekday_lexicon_aliases():
    lex = weekday_lexicon("hi-IN")
    assert lex["गुरुवार"] == lex["बृहस्पतिवार"] == 3


def test_convozen_interface_conventions():
    evs = [Event(seq=0, id="E1", type="call_started"),
           Event(seq=1, id="E2", type="agent_generated", raw_text="नमस्ते, मैं Neha बोल रही हूँ, आपकी गाड़ी के बारे में"),
           Event(seq=2, id="E3", type="customer_speech", reference_text="हाँ", overlaps_with=["E2"]),
           Event(seq=3, id="E4", type="barge_in", caused_by=["E3"]),
           Event(seq=4, id="E5", type="tts_interrupted", source_event_id="E2", delivered_text="नमस्ते, मैं Neha",
                 undelivered_text=" बोल रही हूँ, आपकी गाड़ी के बारे में"),
           Event(seq=5, id="E6", type="no_input", duration_ms=5000),
           Event(seq=6, id="E7", type="stt_inaudible", source_event_id="E3")]
    for e in evs:
        e.visibility = ["agent", "evaluator"] if e.type not in ("customer_speech",) else ["customer"]
    msgs = render(evs, CONVOZEN_VERSION, direction="outbound")
    assert msgs[0].content.startswith("<session_metadata>") and msgs[0].content.endswith("welcome message")
    assert msgs[1].content == "नमस्ते, मैं Neha ---"
    assert [m.content for m in msgs[2:]] == [PROD_NO_INPUT, PROD_INAUDIBLE]


def test_delivery_moves_on_workshop_clock():
    from zen.domains.automotive.sandbox import _add_workshop_hours
    assert _add_workshop_hours("2026-11-16T18:00:00+05:30", 2.5).startswith("2026-11-17T10:30")


def test_register_retrieval_is_language_scoped_and_deterministic():
    from zen.linguistics.colloquial import RegisterEntry, retrieve
    mk = lambda i, lang, fn: RegisterEntry(f"COL-{i}", lang, "banking", "w", "s", i, "", f"f{i}", "", f"ठीक c{i}", "", "",
                                           "too_formal", "High", functions=[fn])
    pool = [mk(1, "hi-IN", "time_schedule"), mk(2, "ta-IN", "time_schedule"), mk(3, "hi-IN", "closing")]
    a = retrieve(pool, language="hi-IN", scenario_id="AUT-ARCH-RESCHEDULE", k=5, seed=1)
    assert {e.language for e in a} == {"hi-IN"} and a == retrieve(pool, language="hi-IN", scenario_id="AUT-ARCH-RESCHEDULE", k=5, seed=1)
