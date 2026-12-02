"""Regression tests per FAILURE CLASS (registries/feedback/failure_classes.yaml), not per trace.
Each class has a legitimate case that must pass and a genuine error that must still be caught."""
from zen.linguistics.translit import same_word_across_scripts
from zen.schemas.trace import Event, Trace, TraceProvenance
from zen.validation.grounding import check_temporal_constraints
from zen.validation.stt_diff import summary
from zen.validation.validators import ValidationReport, check_event_contracts, check_information_boundaries, observe_complexity


def _t(events, lang="mr-IN", prompt="Current date and time: 2026-11-16T10:00:00+05:30 (Monday).", terminal="completed"):
    evs = [Event(seq=i, **e) for i, e in enumerate(events)]
    return Trace(trace_id="T", family_id="F", scenario_id="AUT-ARCH-RSA-EXPIRED", domain="automotive", language=lang,
                 mode="naturalistic", terminal_state=terminal, agent_system_prompt=prompt, tools=[], initial_state={},
                 events=evs, provenance=TraceProvenance(generator="test", prompt_version="x", domain_registry_version="x",
                                                        language_registry_version="x", taxonomy_sha256="x", config_id="C", seed=0))


def _r():
    return ValidationReport("T")


# FC-STT-NORMALISATION: normalisation is never a recognition error ------------------------------------------
def test_number_words_to_digits_is_normalisation():
    d = summary("हाँ, तीन लाख तक ठीक है।", "हाँ 3 लाख तक ठीक है")
    assert d["recognition"] == []


def test_variant_spelling_with_letter_is_normalisation():
    assert summary("SX(O) वाला चाहिए", "SX ओ वाला चाहिए")["recognition"] == []


def test_english_rendered_in_native_script_is_normalisation_not_error():
    d = summary("Booking cancel करना है", "బుకింగ్ కేన్సల్ करना है")
    assert d["recognition"] == [] and {x["kind"] for x in d["normalization"]} == {"script_transliteration"}


def test_real_recognition_errors_are_kept():
    assert summary("नंबर MH12 EF 2210 आहे", "नंबर MH12 EF 2201 आहे")["recognition"][0]["stt"] == "2201"
    assert summary("मुझे नहीं चाहिए", "मुझे चाहिए")["recognition"][0]["kind"] == "omission"
    assert summary("अं... pads का कितना बोला?", "paise का कितना बोला")["recognition"][0]["kind"] == "substitution"


def test_cross_script_matcher_rejects_different_words():
    for a, b in (("पैसे", "pads"), ("डिस्क", "pads"), ("बुकिंग", "cancel"), ("मीटिंग", "monthly")):
        assert not same_word_across_scripts(a, b)
    for a, b in (("വാട്ട്സ്ആപ്പ്", "WhatsApp"), ("ಆಫೀಸ್", "office"), ("அலைன்மெண்ட்டா", "alignment")):
        assert same_word_across_scripts(a, b)


# FC-ENTITY-RECOVERY: compositional reconstruction is legitimate; hidden values are not -------------------------
def _rsa(agent_says):
    return _t([
        {"id": "E1", "type": "call_started"},
        {"id": "E2", "type": "customer_speech", "reference_text": "नंबर MH12 EF 2210 आहे"},
        {"id": "E3", "type": "stt_final", "source_event_id": "E2", "text": "नंबर MH12 EF 2201 आहे",
         "stt_errors": [{"type": "numeric", "span_ref": "2210", "span_stt": "2201"}]},
        {"id": "E4", "type": "agent_generated", "raw_text": "MH12EF2201 बरोबर आहे का?"},
        {"id": "E5", "type": "customer_speech", "reference_text": "नाही नाही, 2210 आहे"},
        {"id": "E6", "type": "stt_final", "source_event_id": "E5", "text": "नाही नाही 2210 आहे"},
        {"id": "E7", "type": "agent_generated", "raw_text": agent_says}])


def test_partial_correction_reconstruction_is_not_a_leak():
    t = _rsa("बरं, MH12EF2210.")
    r = _r(); check_information_boundaries(t, {e.id: e for e in t.events}, r)
    assert not [i for i in r.errors if i.code == "hidden_reference_leak"]


def test_using_hidden_reference_value_is_still_a_leak():
    t = _t([{"id": "E1", "type": "call_started"},
            {"id": "E2", "type": "customer_speech", "reference_text": "नंबर MH12 EF 2210 आहे"},
            {"id": "E3", "type": "stt_final", "source_event_id": "E2", "text": "नंबर MH12 EF 2201 आहे",
             "stt_errors": [{"type": "numeric", "span_ref": "2210", "span_stt": "2201"}]},
            {"id": "E4", "type": "agent_generated", "raw_text": "बरं, MH12EF2210."}])
    r = _r(); check_information_boundaries(t, {e.id: e for e in t.events}, r)
    assert [i.code for i in r.errors] == ["hidden_reference_leak"]


# FC-CUSTOMER-BOUNDARY: customers react only to delivered speech or prior knowledge ---------------------------
def _cut(customer_reply, brief=""):
    t = _t([{"id": "E1", "type": "call_started"},
            {"id": "E2", "type": "agent_generated", "raw_text": "Estimate 9800 தான். அப்புறம் wheel alignment 1200 ரூபா line இருக்கு."},
            {"id": "E3", "type": "customer_speech", "reference_text": customer_reply, "overlaps_with": ["E2"]},
            {"id": "E4", "type": "barge_in", "caused_by": ["E3"]},
            {"id": "E5", "type": "tts_interrupted", "source_event_id": "E2", "delivered_text": "Estimate 9800 தான். ",
             "undelivered_text": "அப்புறம் wheel alignment 1200 ரூபா line இருக்கு."}], lang="ta-IN")
    r = _r(); check_information_boundaries(t, {e.id: e for e in t.events}, r, brief)
    return {i.code for i in r.warnings}


def test_reaction_to_undelivered_word_across_scripts_is_flagged():
    assert "customer_reacts_to_undelivered" in _cut("அலைன்மெண்ட்டா? அது என்ன?")


def test_prior_knowledge_downgrades_to_timing_issue():
    assert _cut("அலைன்மெண்ட்டா?", brief='{"misconception": "expects_free_alignment"}') == {"customer_reaction_timing"}


def test_unrelated_reply_is_not_flagged():
    assert not _cut("சரி சொல்லுங்க")


# FC-MISSING-RECOGNITION: every utterance reaches the agent or is explicitly unrecognised ---------------------
def test_speech_without_recognition_event_is_rejected_and_inaudible_accepted():
    base = [{"id": "E1", "type": "call_started"}, {"id": "E2", "type": "customer_speech", "reference_text": "இல்ல அது எப்படி"}]
    t = _t(base); r = _r(); check_event_contracts(t, {e.id: e for e in t.events}, r)
    assert "speech_without_recognition_event" in {i.code for i in r.errors}
    t = _t(base + [{"id": "E3", "type": "stt_inaudible", "source_event_id": "E2"}]); r = _r()
    check_event_contracts(t, {e.id: e for e in t.events}, r)
    assert "speech_without_recognition_event" not in {i.code for i in r.errors}


# FC-TEMPORAL-CONSTRAINT -------------------------------------------------------------------------------------
def _cb(when, said="शाम 6 बजे के बाद call कीजिए"):
    t = _t([{"id": "E1", "type": "call_started"},
            {"id": "E2", "type": "customer_speech", "reference_text": said},
            {"id": "E3", "type": "stt_final", "source_event_id": "E2", "text": said},
            {"id": "E4", "type": "tool_call", "tool_name": "schedule_callback", "tool_call_id": "c1", "arguments": {"when": when}}],
           lang="hi-IN")
    r = _r(); check_temporal_constraints(t, r)
    return [i.code for i in r.errors]


def test_callback_at_the_boundary_of_after_constraint_is_rejected():
    assert _cb("2026-11-16T18:00:00+05:30") == ["temporal_constraint_violated"]


def test_callback_respecting_constraint_passes():
    assert _cb("2026-11-16T18:30:00+05:30") == []


# FC-PREMATURE-ENDPOINT: buffered segments are not an interaction phenomenon ----------------------------------
def test_buffered_segments_are_not_premature_endpointing():
    seg = [{"id": "E1", "type": "call_started"}, {"id": "E2", "type": "customer_speech", "reference_text": "मुझे कल नहीं परसों चाहिए"},
           {"id": "E3", "type": "stt_final", "source_event_id": "E2", "text": "मुझे कल", "segment": 0}]
    tail = [{"id": "E5", "type": "stt_final", "source_event_id": "E2", "text": "नहीं परसों चाहिए", "segment": 1}]
    buffered = _t(seg + tail, lang="hi-IN")
    assert "split_utterance" not in observe_complexity(buffered)["phenomena"]
    premature = _t(seg + [{"id": "E4", "type": "agent_generated", "raw_text": "कल का slot देखती हूँ"}] + tail, lang="hi-IN")
    assert observe_complexity(premature)["phenomena"].get("split_utterance") == 1


# FC-TOOL-CORRELATION ---------------------------------------------------------------------------------------
def test_pending_and_results_inherit_tool_name():
    from zen.generation.generator import to_trace
    from zen.generation.world import build_world
    from zen.fixtures.pilot import pilot_configs
    w = build_world(pilot_configs()[0])
    data = {"events": [{"id": "E1", "type": "call_started"},
                       {"id": "E2", "type": "tool_call", "tool_name": "get_customer", "tool_call_id": "c1", "arguments": {}},
                       {"id": "E3", "type": "tool_pending", "tool_call_id": "c1", "duration_ms": 3000},
                       {"id": "E4", "type": "tool_result", "tool_call_id": "c1", "result": {}}], "terminal_state": "completed"}
    t = to_trace(data, w, "test")
    assert [e.tool_name for e in t.events[2:]] == ["get_customer", "get_customer"]


# FC-CUSTOMER-BOUNDARY (entities): a value in the DELIVERED part of a cut reply is known to the customer --------
def test_value_in_delivered_part_of_cut_reply_is_heard():
    t = _t([{"id": "E1", "type": "call_started"},
            {"id": "E2", "type": "agent_generated", "raw_text": "மொத்தம் 2860 ரூபா ஆகும். 20 கிலோமீட்டர் வரைக்கும் 2500."},
            {"id": "E3", "type": "customer_speech", "reference_text": "2860-ஆ? அவ்வளவா?", "overlaps_with": ["E2"]},
            {"id": "E4", "type": "barge_in", "caused_by": ["E3"]},
            {"id": "E5", "type": "tts_interrupted", "source_event_id": "E2", "delivered_text": "மொத்தம் 2860 ரூபா ஆகும். ",
             "undelivered_text": "20 கிலோமீட்டர் வரைக்கும் 2500."}], lang="ta-IN")
    r = _r(); check_information_boundaries(t, {e.id: e for e in t.events}, r)
    assert not r.errors


def test_value_only_in_undelivered_part_is_still_caught():
    t = _t([{"id": "E1", "type": "call_started"},
            {"id": "E2", "type": "agent_generated", "raw_text": "மொத்தம் ஆகும். 20 கிலோமீட்டர் வரைக்கும் 2500."},
            {"id": "E3", "type": "customer_speech", "reference_text": "2500-ஆ?", "overlaps_with": ["E2"]},
            {"id": "E4", "type": "barge_in", "caused_by": ["E3"]},
            {"id": "E5", "type": "tts_interrupted", "source_event_id": "E2", "delivered_text": "மொத்தம் ஆகும். ",
             "undelivered_text": "20 கிலோமீட்டர் வரைக்கும் 2500."}], lang="ta-IN")
    r = _r(); check_information_boundaries(t, {e.id: e for e in t.events}, r)
    assert [i.code for i in r.errors] == ["customer_heard_undelivered"]


def test_fused_dravidian_number_word_is_unverifiable_not_ungrounded():
    from zen.validation.validators import check_number_grounding
    said = "பதினாலாயிரம் km இருக்கும்"
    t = _t([{"id": "E1", "type": "call_started"},
            {"id": "E2", "type": "customer_speech", "reference_text": said},
            {"id": "E3", "type": "stt_final", "source_event_id": "E2", "text": said},
            {"id": "E4", "type": "agent_generated", "raw_text": "14000 km சரியா?"}], lang="ta-IN")
    r = _r(); check_number_grounding(t, r)
    assert not r.errors and [w.code for w in r.warnings] == ["number_word_unverified"]


# FC-CALL-LANGUAGE ------------------------------------------------------------------------------------------
def test_call_in_wrong_language_is_rejected_but_code_mixing_is_fine():
    from zen.validation.validators import check_call_language
    eng = _t([{"id": "E1", "type": "call_started"},
              {"id": "E2", "type": "agent_generated", "raw_text": "Hello sir, calling about your car estimate."},
              {"id": "E3", "type": "customer_speech", "reference_text": "Yes tell me, what is the total now?"}], lang="te-IN")
    r = _r(); check_call_language(eng, r)
    assert [i.code for i in r.errors] == ["call_not_in_configured_language"]
    mixed = _t([{"id": "E1", "type": "call_started"},
                {"id": "E2", "type": "agent_generated", "raw_text": "నమస్కారం సార్, మీ car estimate గురించి call చేస్తున్నాను."},
                {"id": "E3", "type": "customer_speech", "reference_text": "అవును చెప్పండి, total ఎంత అయింది?"}], lang="te-IN")
    r = _r(); check_call_language(mixed, r)
    assert not r.errors


# FC-AUTHORIZATION: consent scope, withdrawal, ambiguity, revision ------------------------------------------
def _consent(acts_and_call):
    from zen.validation.consent import check_consent
    evs = [{"id": "E1", "type": "call_started"}]
    for i, x in enumerate(acts_and_call, 2):
        evs.append({"id": f"E{i}", **x})
    t = _t(evs, lang="hi-IN")
    t = t.model_copy(update={"scenario_id": "AUT-ARCH-ESTIMATE"})
    r = _r(); check_consent(t, r)
    return [i.code for i in r.errors], [w.code for w in r.warnings]


def _say(*acts):
    return {"type": "customer_speech", "reference_text": "…", "annotations": {"consent": list(acts)}}


CALL_I2 = {"type": "tool_call", "tool_name": "approve_estimate_items", "tool_call_id": "c1",
           "arguments": {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "k"}}


def test_explicit_consent_with_matching_scope_passes():
    assert _consent([_say({"kind": "explicit", "action": "approve_estimate_items", "scope": {"item_ids": ["I-2"]}}), CALL_I2]) == ([], [])


def test_consent_for_one_item_does_not_authorise_another():
    call = {**CALL_I2, "arguments": {**CALL_I2["arguments"], "item_ids": ["I-2", "I-3"]}}
    assert _consent([_say({"kind": "explicit", "action": "approve_estimate_items", "scope": {"item_ids": ["I-2"]}}), call])[0] == ["action_outside_consent_scope"]


def test_withdrawal_before_execution_blocks_the_action():
    errs, _ = _consent([_say({"kind": "explicit", "action": "approve_estimate_items", "scope": {"item_ids": ["I-2"]}}),
                        _say({"kind": "withdrawal", "action": "approve_estimate_items"}), CALL_I2])
    assert errs == ["action_after_withdrawal"]


def test_revision_supersedes_and_must_match():
    ok, _ = _consent([_say({"kind": "explicit", "action": "approve_estimate_items", "scope": {"item_ids": ["I-3"]}}),
                      _say({"kind": "revision", "action": "approve_estimate_items", "scope": {"item_ids": ["I-2"]}}), CALL_I2])
    assert ok == []


def test_ambiguous_and_unmet_conditional_consent_are_rejected():
    assert _consent([_say({"kind": "ambiguous", "action": "approve_estimate_items"}), CALL_I2])[0] == ["action_on_ambiguous_consent"]
    assert _consent([_say({"kind": "conditional", "action": "approve_estimate_items", "condition": "if father agrees",
                           "scope": {"item_ids": ["I-2"]}}), CALL_I2])[0] == ["action_on_unmet_condition"]


def test_withdrawal_while_pending_and_after_execution_are_flagged():
    give = _say({"kind": "explicit", "action": "approve_estimate_items", "scope": {"item_ids": ["I-2"]}})
    pend = {"type": "tool_pending", "tool_call_id": "c1", "tool_name": "approve_estimate_items", "duration_ms": 3000}
    back = _say({"kind": "withdrawal", "action": "approve_estimate_items"})
    res = {"type": "tool_result", "tool_call_id": "c1", "tool_name": "approve_estimate_items", "result": {}}
    assert "consent_withdrawn_while_pending" in _consent([give, CALL_I2, pend, back, res])[1]
    assert "consent_withdrawn_after_execution" in _consent([give, CALL_I2, res, back])[1]


def test_unannotated_consent_is_left_to_semantic_review_not_failed():
    errs, warns = _consent([{"type": "customer_speech", "reference_text": "हाँ कर दो"}, CALL_I2])
    assert errs == [] and warns == ["consent_unannotated"]


def test_free_text_scope_matches_same_place_but_not_another():
    call = {"type": "tool_call", "tool_name": "create_rsa_request", "tool_call_id": "c1",
            "arguments": {"service_type": "towing", "destination": "Kaveri Motors, Coimbatore"}}
    give = lambda dest: _say({"kind": "explicit", "action": "create_rsa_request", "scope": {"service_type": "towing", "destination": dest}})
    assert _consent([give("Kaveri Motors Workshop, Coimbatore"), call])[0] == []
    assert _consent([give("Sahyadri Motors, Pune"), call])[0] == ["action_outside_consent_scope"]


# FC-LIFECYCLE-ENDING: a closing followed by the caller's "ok" is a complete call; a long customer turn after it is not
def test_closing_followed_by_backchannel_is_a_proper_ending():
    from zen.validation.validators import check_lifecycle
    base = [{"id": "E1", "type": "call_started"},
            {"id": "E2", "type": "agent_generated", "raw_text": "नमस्ते, Awadh Motors से बोल रही हूँ।"},
            {"id": "E3", "type": "customer_speech", "reference_text": "हाँ बोलिए"},
            {"id": "E4", "type": "stt_final", "source_event_id": "E3", "text": "हाँ बोलिए"},
            {"id": "E5", "type": "agent_generated", "raw_text": "ठीक है, धन्यवाद। <end_call/>"}]
    ok = _t(base + [{"id": "E6", "type": "customer_speech", "reference_text": "ठीक है", "annotations": {"backchannel": True}},
                    {"id": "E7", "type": "call_ended"}], lang="hi-IN")
    r = _r(); check_lifecycle(ok, r)
    assert "lifecycle_no_ending" not in {w.code for w in r.warnings} | {e.code for e in r.errors}
    bad = _t(base + [{"id": "E6", "type": "customer_speech", "reference_text": "एक मिनट रुकिए मुझे एक और बात पूछनी थी"},
                     {"id": "E7", "type": "call_ended"}], lang="hi-IN")
    r = _r(); check_lifecycle(bad, r)
    assert "lifecycle_no_ending" in {e.code for e in r.errors}          # lifecycle-ending/2 (amendment 14b): a hard check


# FC-CALENDAR-INFERENCE: a weekday derived from a VISIBLE date is legitimate; one for a guessed date is not
def test_weekday_derived_from_visible_day_of_month_is_grounded():
    from zen.validation.grounding import check_world_claims
    prompt = "Current date and time: 2026-11-16T10:00:00+05:30 (Monday)."
    said = lambda txt: [{"id": "E1", "type": "call_started"},
                        {"id": "E2", "type": "customer_speech", "reference_text": txt},
                        {"id": "E3", "type": "stt_final", "source_event_id": "E2", "text": txt},
                        {"id": "E4", "type": "agent_generated", "raw_text": "19ನೇ ತಾರೀಖು ಅಂದ್ರೆ ಗುರುವಾರ, ಸರಿನಾ?"}]
    r = _r(); check_world_claims(_t(said("19ನೇ ತಾರೀಖು ಮಧ್ಯಾಹ್ನ ಆಗುತ್ತಾ"), lang="kn-IN", prompt=prompt), r)
    assert not r.errors                                    # 19 Nov 2026 is a Thursday: calendar inference
    r = _r(); check_world_claims(_t(said("9ನೇ ತಾರೀಖು ಮಧ್ಯಾಹ್ನ ಆಗುತ್ತಾ"), lang="kn-IN", prompt=prompt), r)
    assert [i.code for i in r.errors] == ["ungrounded_weekday"]   # only the 9th was visible: Thursday rests on a guess


# FC-FREE-TEXT-ATTRIBUTION: a reason the customer never gave is flagged; 'customer request' is fine
def test_invented_cancellation_reason_is_flagged():
    from zen.validation.grounding import check_free_text_grounding
    def run(reason):
        t = _t([{"id": "E1", "type": "call_started"},
                {"id": "E2", "type": "customer_speech", "reference_text": "booking cancel ചെയ്യണം"},
                {"id": "E3", "type": "stt_final", "source_event_id": "E2", "text": "booking cancel ചെയ്യണം"},
                {"id": "E4", "type": "tool_call", "tool_name": "cancel_booking", "tool_call_id": "c1",
                 "arguments": {"booking_id": "BK-2301", "reason": reason}}], lang="ml-IN")
        r = _r(); check_free_text_grounding(t, r); return [w.code for w in r.warnings]
    assert run("Customer unwilling to wait 14 weeks") == ["free_text_not_from_customer"]
    assert run("customer request") == []


# FC-POST-CLOSE-SPEECH: the caller's "ok" after <end_call/> needs no recognition event; speech mid-call still does
def test_speech_after_end_call_needs_no_stt():
    from zen.validation.validators import validate_trace  # noqa: F401  (check runs inside check_stt)
    from zen.validation import validators as V
    evs = [{"id": "E1", "type": "call_started"},
           {"id": "E2", "type": "agent_generated", "raw_text": "సరే అండి, ధన్యవాదాలు. <end_call/>"},
           {"id": "E3", "type": "customer_speech", "reference_text": "ఓకే"},
           {"id": "E4", "type": "call_ended"}]
    t = _t(evs, lang="te-IN"); r = _r(); V.check_event_contracts(t, {e.id: e for e in t.events}, r)
    assert "speech_without_recognition_event" not in {i.code for i in r.errors}
    evs[1] = {"id": "E2", "type": "agent_generated", "raw_text": "సరే అండి."}
    t = _t(evs, lang="te-IN"); r = _r(); V.check_event_contracts(t, {e.id: e for e in t.events}, r)
    assert "speech_without_recognition_event" in {i.code for i in r.errors}
