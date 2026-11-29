"""Known answers, round 6 (owner, 2026-11-27): call language, persona pool, plates by region, agent persona/address, STT tags."""
import json
import re
from pathlib import Path

FIX = Path(__file__).resolve().parents[1] / "fixtures/v2"


def test_p506_007_romanised_hindi_in_tamil_call_is_rejected():
    from zen.engine.v2_gates import address_issues, language_issues
    d = json.loads((FIX / "P506-007.json").read_text())
    assert d["plan"]["language"] == "ta-IN"
    assert any("romanised hi-IN" in x for x in language_issues(d["trace"], "ta-IN"))
    assert address_issues(d["trace"])                                  # a male agent addressed with the female form


def test_language_gate_known_answers():
    from zen.engine.v2_gates import language_issues
    tr = lambda *ts: {"events": [{"id": f"E{i}", "type": "customer_speech", "text": t} for i, t in enumerate(ts)]}
    assert not language_issues(tr("சரி, என் car service எப்போ முடியும்?", "booking number BK-1815"), "ta-IN")
    assert language_issues(tr("मेरी गाड़ी कहाँ है?"), "ta-IN")                       # Devanagari in a Tamil call
    assert language_issues(tr("haan ji mera booking kab hoga"), "ta-IN")
    assert language_issues(tr("enna aachu, vandi eppo varum sollunga"), "hi-IN")
    assert not language_issues(tr("haan ji mera booking kab hoga"), "hi-IN")
    assert not language_issues(tr("சரி।"), "ta-IN")                                 # a danda is punctuation, not Hindi


def test_localised_situation_takes_plan_persona_and_register(monkeypatch):
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
    monkeypatch.setattr(sys, "argv", ["x", "--profile", "zen-v2-single"])
    import os
    saved = dict(os.environ)
    try:
        import v2_run as R                          # v2_run sets ZEN_PROFILE + the v2 env at import: restore it, or later tests run as v2
        d = json.loads((FIX / "P506-007.json").read_text())
        s = R.mock_situation(d["plan"])
    finally:
        os.environ.clear(); os.environ.update(saved)
    assert s.customer.persona.split(",")[0] == d["plan"]["persona"]["name"] and "Tamil" in s.speech_profile["register"]
    from zen.simulation.persona import POOLS
    assert d["plan"]["persona"]["name"] in {f for _, f in POOLS["ta-IN"]["NAMES"]}


def test_plates_follow_dealer_city_and_agent_persona():
    from zen.simulation.author_mode import AGENTS, CITIES
    from zen.simulation.world_check import plate_issues
    assert plate_issues({"context": {"city": "Madurai"}, "v": {"registration": "BR01AB1234"}})
    assert not plate_issues({"context": {"city": "Madurai"}, "v": {"registration": "TN59AB1234"}})
    for lang, L in AGENTS.items():
        assert {g for _, g in L} == {"male", "female"} and len({n for n, _ in L}) == len(L)
    assert all(r[:2] in ("UP", "DL") for _, _, r in CITIES["hi-IN"]) and all(r[:2] == "TN" for _, _, r in CITIES["ta-IN"])


def test_address_gate_by_agent_gender():
    from zen.engine.v2_gates import address_issues
    tr = lambda g, said: {"agent_system_prompt": f"x\n\nAGENT PERSONA: you are Priya ({g}); ...", "events": [{"id": "E1", "type": "customer_speech", "text": said}]}
    assert address_issues(tr("male", "ma'am, मेरी booking बताइए")) and not address_issues(tr("female", "ma'am, मेरी booking बताइए"))
    assert address_issues(tr("female", "சார், என் வண்டி"))


def test_digit_rendering_is_not_a_confusion():
    from zen.simulation.runtime import Runtime
    import inspect
    assert "rendering_only" in inspect.getsource(Runtime)
    from zen.simulation import author_mode as AM
    src = inspect.getsource(AM)
    assert 'rendering_only = v2_on() and not (err and err.get("planted"))' in src


def test_confusion_first_clean_id_never_in_agent_speech():
    from zen.engine import planted_lines as PL
    from zen.simulation.stt_channel import confuse
    st = {"bookings": {"BK-1815": {}}}
    pl = PL.lines({"conditions": [{"condition": "stt_confusion:booking_id", "caller_turn": 2}]}, "hi-IN", {}, st)
    rc = pl[2]["recognised"]
    assert rc == {"clean": "BK-1815", "heard": confuse("BK-1815", "hi-IN"), "type": "digit"} and rc["heard"] != rc["clean"]   # replay applies the same form
    blk = PL.block(pl); assert "RECOGNISES «BK-1815» as «BK-1850»" in blk and "never says or uses «BK-1815»" in blk
    T = lambda *x: [dict(t) for t in x]
    base = [{"speaker": "agent", "text": "नमस्ते"}, {"speaker": "customer", "said": "hello"}, {"speaker": "agent", "text": "booking नंबर?"},
            {"speaker": "customer", "said": "मेरा booking number BK-1815 है।"}]
    bad = T(*base, {"speaker": "agent_tool", "name": "get_booking", "arguments": {"booking_id": "BK-1815"}},
            {"speaker": "agent", "text": "जी, BK 1815 मिल गई।"})
    got = PL.clean_id_after_confusion(bad, pl)
    assert set(got) == {4, 5}                                                     # the lookup and the agent speech (any spacing)
    good = T(*base, {"speaker": "agent", "text": "BK-1850, सही है?"}, {"speaker": "customer", "said": "नहीं, BK-1815"},
             {"speaker": "agent", "text": "जी, BK-1815, देखती हूँ।"})
    assert PL.clean_id_after_confusion(good, pl) == {}                            # after the caller repeats it, it is known


def test_precompute_never_uses_mock_idempotency_key():
    # P507-028: the mock author's fixed "mock-k1" reached a real call through precompute
    from zen.simulation.author_mode import precompute, remap_ids, vary_records
    from zen.simulation.situation import build, load, situations_dir
    for f in sorted(situations_dir().glob("*.yaml"))[:40]:
        s = load(f); w = build(s)
        for t, v in precompute(w).items():
            k = (v.get("arguments") or {}).get("idempotency_key")
            assert k != "mock-k1" and (k is None or k.startswith("idem-")), (f.name, t, k)


def test_script_per_word_gate():
    from zen.engine.v2_gates import script_issues, translit_words
    assert translit_words("சாரி, உங்க நம்பர் கன்ஃபர்ம் பண்ணட்டுமா?", "ta-IN") == ["சாரி", "நம்பர்", "கன்ஃபர்ம்"]
    assert translit_words("जी, आपका नंबर मिल गया", "hi-IN") == ["नंबर"]
    assert not translit_words("சரி, உங்க booking number confirm ஆயிடுச்சு.", "ta-IN")
    tr = {"events": [{"id": "E1", "type": "agent_generated", "raw_text": "जी, booking number confirm हो गया।"}]}
    assert not script_issues(tr, "hi-IN")


def test_promise_without_action_gate():
    from zen.engine.v2_gates import promise_issues
    ag = lambda t: {"id": "E1", "type": "agent_generated", "raw_text": t}
    assert promise_issues({"events": [ag("मैं आपको WhatsApp पर link भेज देती हूँ।")]})
    assert promise_issues({"events": [ag("நான் உங்களுக்கு நாளைக்கு call பண்றேன்.")]})
    assert not promise_issues({"events": [ag("मैं link भेज देती हूँ।"), {"id": "E2", "type": "tool_call", "tool_name": "send_document"}]})
    assert not promise_issues({"events": [ag("जी, आपकी booking confirm है।")]})


TIME_RX = __import__("re").compile(r"\d|बजे|मिनट|घंटे|कल|परसों|मणி|மணி|நிமிஷ|நாளைக்கு|tomorrow|minute", __import__("re").I)


def test_every_prompt_example_passes_script_promise_and_time_checks():
    from zen.engine.v2_gates import PROMISE, translit_words
    from zen.simulation import author_mode as AM
    ex = [(l, x) for l, xs in AM.EXAMPLE_TURNS.items() for x in xs] + list(AM.SCRIPT_EX.items()) + [(l, v[1]) for l, v in AM.NO_TIME.items()]
    for lang, x in ex:
        assert not translit_words(x, lang), (lang, x)
        assert not any(rx.search(x) for rx in PROMISE.values()), (lang, x)
        assert not TIME_RX.search(x), (lang, x)
    for lang, (bad, good) in AM.NO_TIME.items():
        assert TIME_RX.search(bad)                               # the counter-example really states a time


def test_precomp_block_compact_and_fails_loudly():
    import pytest
    from zen.simulation import author_mode as AM
    blk = AM.precomp_block({"get_booking": {"arguments": {"booking_id": "BK-1"}, "returns": {"a": 1}}}, "hi-IN")
    assert '{"get_booking":{"arguments":{"booking_id":"BK-1"}' in blk
    with pytest.raises(ValueError, match="refusing to cut"):
        AM.precomp_block({"x": {"returns": "y" * (AM.PRECOMP_MAX + 10)}}, "hi-IN")


def test_confusion_repair_only_when_clean_value_present():
    from zen.simulation.author_mode import _has_clean
    assert _has_clean("जी, BK 1815 मिल गई", "BK-1815") and not _has_clean("जी, BK-1850 सही है?", "BK-1815")
    import inspect
    from zen.simulation import author_mode as AM
    src = inspect.getsource(AM._run)
    assert src.count("_has_clean(") >= 2 and "rc[\"turn\"] not in confusion_repaired" not in src
