"""Diagnostic-target preservation: a regenerated call must not silently lose its target."""
from zen.evaluation.targets import check
from zen.schemas.trace import Event, Trace, TraceProvenance


def _t(ref, stt):
    ev = [Event(seq=0, id="E1", type="call_started"),
          Event(seq=1, id="E2", type="customer_speech", reference_text=ref),
          Event(seq=2, id="E3", type="stt_final", source_event_id="E2", text=stt)]
    return Trace(trace_id="T", family_id="F", scenario_id="S", domain="automotive", language="ta-IN", mode="diagnostic",
                 terminal_state="completed", agent_system_prompt="", tools=[], initial_state={}, events=ev,
                 provenance=TraceProvenance(generator="t", prompt_version="v5", domain_registry_version="x",
                                            language_registry_version="x", taxonomy_sha256="x", config_id="C", seed=0))


def test_spoken_number_substitution_realises_numeric_target():
    t = _t("நாப்பதாயிரம் கிலோமீட்டர்", "பதினாலாயிரம் கிலோமீட்டர்")
    assert check(t, "A04.S01.V07")["status"] == "realised"
    assert check(t, "A04.S01.V02")["status"] == "not_realised"   # a number error is not a proper-noun distortion


def test_near_spelling_brand_does_not_realise_any_stt_target():
    t = _t("Creta வாங்கலாம்னு", "Greta வாங்கலாம்னு")
    assert check(t, "A04.S01.V07")["status"] == "not_realised"
    assert check(t, "A04.S01.V02")["status"] == "not_realised"


def test_non_structural_target_needs_discovery():
    t = _t("சரி", "சரி")
    assert check(t, "A07.S03.V01")["status"] == "unverified"
    assert check(t, "A07.S03.V01", {"A07.S03"})["status"] == "realised"
    assert check(t, "A07.S03.V01", {"A05.S05"})["status"] == "not_realised"


def test_digit_change_with_clitic_is_recognition_not_formatting():
    from zen.validation.stt_diff import summary
    d = summary("19-ന് ആണോ", "10 ന് ആണോ")
    assert [x["kind"] for x in d["recognition"]] == ["number_substitution"] and not d["normalization"]
    assert check(_t("19-ന് ആണോ", "10 ന് ആണോ"), "A04.S01.V07")["status"] == "realised"
    assert summary("19ನೇ ತಾರೀಖು", "10 9ನೇ ತಾರೀಖು")["recognition"][0]["kind"] == "number_segmentation"  # unchanged
