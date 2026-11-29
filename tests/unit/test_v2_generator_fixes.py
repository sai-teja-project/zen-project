"""FINAL PLAN A2: stt-channel/1, stt-confusions/1, realism-gate/1 (v2 generation, ZEN_V2=1)."""
import pytest
from zen.simulation import realism_gate as R
from zen.simulation import stt_channel as S


@pytest.mark.parametrize("text,out", [
    ("मेरा बिल अठारह हज़ार पाँच सौ आया", "मेरा बिल 18500 आया"), ("मुझे दो लाख चाहिए", "मुझे 200000 चाहिए"),
    ("do lakh pachaas hazaar", "250000"), ("kal teen baje", "kal 3 baje"), ("पंद्रह तारीख को", "15 तारीख को"),
    ("ஒரு லட்சத்து இருபதாயிரம் ரூபாய்", "120000 ரூபாய்"),
    ("एक बात बताइए", "एक बात बताइए"),                                 # article 'one' stays a word
])
def test_number_words_to_digits(text, out):
    assert S.channel(text, "hi-IN", [])[0] == out


def test_record_form_for_ids():
    assert S.channel("गाड़ी MH 12 AB 1234 है", "hi-IN", ["MH12AB1234"])[0] == "गाड़ी MH12AB1234 है"
    assert S.channel("job card jc 4471", "hi-IN", ["JC-4471"])[0] == "job card JC-4471"


def test_confusions_are_whole_groups_and_uncalibrated():
    assert S.confusions()["calibrated_from_real_stt"] is False
    assert S.confuse("15", "hi-IN") == "50" and S.confuse("15000", "hi-IN") == "50000" and S.confuse("18500", "hi-IN") == "80500"
    assert S.confuse("2026-11-18", "hi-IN") is None                    # never an impossible date
    assert S.confuse("सोमवार को", "hi-IN") == "मंगलवार को" and S.confuse("999", "hi-IN") is None
    assert S.confuse("16", "ta-IN") == "60"


def test_stt_gate_in_validator(monkeypatch):
    from types import SimpleNamespace
    from zen.validation.validators import ValidationReport, check_stt_script
    mk = lambda txt: SimpleNamespace(events=[SimpleNamespace(id="E1", type="stt_final", text=txt, annotations={})], language="hi-IN")
    monkeypatch.setenv("ZEN_V2", "1")
    r = ValidationReport(trace_id="x"); check_stt_script(mk("मेरा बिल अठारह हज़ार आया"), r)
    assert "stt_number_words" in {e.code for e in r.errors}
    r = ValidationReport(trace_id="x"); check_stt_script(mk("मेरा बिल 18000 आया"), r)
    assert not r.errors


def test_realism_turn_limits():
    a = lambda *ns: [{"type": "agent_generated", "raw_text": " ".join(["w"] * n)} for n in ns]
    assert not R.turn_issues(a(10, 12, 18, 20, 25))
    assert not R.turn_issues(a(22, 23, 24))                             # median over 20 is a batch metric now (amendment 2.11)
    assert R.turn_issues(a(10, 12, 15, 45))                             # p90 > 30
    assert not R.turn_issues(a(30)) and R.turn_issues(a(31))           # < 3 turns: max vs p90 only

def test_outcome_mix_from_production():
    m = R.production_mix()
    assert abs(sum(m.values()) - 1) < 1e-9 and m["dropped_or_incomplete"] > 0.6 and set(m) == set(R.OUTCOMES)
    assert R.mix_distance({k: round(v * 100) for k, v in m.items()}) < 0.02


def test_realised_outcome_rules():
    close = {"type": "agent_generated", "raw_text": "धन्यवाद <end_call/>"}
    assert R.realised_outcome({"events": [{"type": "tool_result", "tool_name": "schedule_callback"}, close]}) == "follow_up_arranged"
    assert R.realised_outcome({"events": [{"type": "agent_generated", "raw_text": "जी"}]}) == "dropped_or_incomplete"
    assert R.realised_outcome({"events": [close]}) == "declined_or_not_interested"


# ---- engine-profiles/1 + stt-production-formats/1 (owner: production mix default; native and romanised as profile options)
@pytest.mark.parametrize("prof,lat,nat", [("zen-v2", 0.723, 0.219), ("zen-v2-native", 0.0, 1.0), ("zen-v2-romanised", 1.0, 0.0)])
def test_profile_script_modes(monkeypatch, prof, lat, nat):
    monkeypatch.delenv("ZEN_V2", raising=False); monkeypatch.setenv("ZEN_PROFILE", prof)
    sh = S.target_script_share("ta-IN"); assert sh["latin"] == lat and sh["native"] == nat
    conv = S.recognition_convention("ta-IN")
    assert ("every caller turn" in conv) == (prof != "zen-v2")


def test_unknown_profile_is_an_error(monkeypatch):
    from zen.simulation.opening import profile
    monkeypatch.setenv("ZEN_PROFILE", "zen-v9")
    with pytest.raises(ValueError):
        profile()


def test_batch_script_check(monkeypatch):
    monkeypatch.setenv("ZEN_PROFILE", "zen-v2")
    r = S.batch_script_check({"hi-IN": ["haan ji booking", "kal 3 baje", "ok"], "ta-IN": ["சரி", "naalaikku varen", "ok sir", "booking pannanum"]})
    assert r["hi-IN"]["within_tolerance"] and r["hi-IN"]["mode"] == "production_mix"
    assert r["ta-IN"]["realised"]["native"] == 0.25


def test_production_formats_are_aggregates_only():
    pf = S.production_formats()
    for lang, f in pf["languages"].items():
        assert set(f) <= {"source", "script_share", "caller_words", "fragment_turn_share_le2_words", "message_split_rate", "empty_turn_share", "turns_with_digits_share"}


def test_confusion_on_id_digit_groups():
    assert S.confuse("BK-1815", "hi-IN") == "BK-1850" and S.confuse("DSP-0013", "hi-IN") == "DSP-0030"
    assert S.confuse("BK-1042", "hi-IN") is None                      # no confusable spoken group
