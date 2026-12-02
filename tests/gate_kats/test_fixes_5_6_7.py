"""Post-GOLD-T5 fixes 5 (number normaliser), 6 (temporal constraint bound to its clause), 7 (display) KATs. No model calls."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src"))
from zen.live import complete as COMPLETE  # noqa: E402
from zen.schemas.trace import Event, Trace, TraceProvenance  # noqa: E402
from zen.simulation.stt_channel import channel  # noqa: E402
from zen.validation.grounding import check_temporal_constraints, constraints_detailed  # noqa: E402


# ---- fix 5 ------------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("said,lang,want", [
    ("पंद्रह-सोलह हज़ार", "hi-IN", "15000-16000"),                    # GOLD-T5 008 E33 (was "pandrah-solh 1000")
    ("pandrah-solah hazaar", "hi-IN", "15000-16000"), ("पंद्रह से सोलह हज़ार", "hi-IN", "15000 से 16000"),
    ("दो-ढाई लाख", "hi-IN", "200000-250000"), ("15-16 hazaar", "hi-IN", "15000-16000"),
    ("डेढ़ लाख", "hi-IN", "150000"), ("2 lakh 50 hazaar", "hi-IN", "250000"), ("sava do lakh", "hi-IN", "225000"),
    ("அரை லட்சம்", "ta-IN", "50000"), ("ரெண்டரை லட்சம்", "ta-IN", "250000")])
def test_fix5_numbers_ranges_lakh_and_fractions(said, lang, want):
    assert channel(said, lang, [])[0] == want


@pytest.mark.parametrize("said", ["100 5 minute", "5 se 6 baje"])
def test_fix5_non_amounts_are_unchanged(said):
    assert channel(said, "hi-IN", [])[0] == said


# ---- fix 6 ------------------------------------------------------------------------------------------------------------------------------
class _R:
    def __init__(self): self.errors = []
    def err(self, code, msg, eid=None): self.errors.append(code)


def _trace(said, tool, when):
    ev = [{"id": "E1", "type": "call_started"}, {"id": "E2", "type": "customer_speech", "reference_text": said},
          {"id": "E3", "type": "stt_final", "source_event_id": "E2", "text": said},
          {"id": "E4", "type": "tool_call", "tool_name": tool, "tool_call_id": "c1", "arguments": {"when": when}}]
    return Trace(trace_id="T", family_id="F", scenario_id="S", domain="automotive", language="hi-IN", mode="naturalistic",
                 terminal_state="completed", agent_system_prompt="", tools=[], initial_state={},
                 events=[Event(seq=i, **e) for i, e in enumerate(ev)],
                 provenance=TraceProvenance(generator="test", prompt_version="x", domain_registry_version="x", language_registry_version="x",
                                            taxonomy_sha256="x", config_id="C", seed=0))


def test_fix6_delivery_question_does_not_constrain_a_callback():
    """GOLD-T5 010: 'छह बजे तक मिलेगी' asks whether the CAR is ready by six; the 13:10 callback is correct."""
    said = "अगर सिर्फ pads करा लूँ तो छह बजे तक मिलेगी?"
    assert constraints_detailed(said)[0]["topic"] == "delivery"
    r = _R(); check_temporal_constraints(_trace(said, "schedule_callback", "2026-11-16T13:10:00+05:30"), r)
    assert r.errors == []


@pytest.mark.parametrize("said,tool,when", [
    ("शाम 6 बजे के बाद call कीजिए", "schedule_callback", "2026-11-16T18:00:00+05:30"),
    ("शाम 6 बजे तक call कीजिए", "schedule_callback", "2026-11-16T18:30:00+05:30"),
    ("kal 5 baje tak slot chahiye", "reschedule_appointment", "2026-11-16T17:30:00+05:30")])
def test_fix6_true_positives_still_fail(said, tool, when):
    r = _R(); check_temporal_constraints(_trace(said, tool, when), r)
    assert r.errors == ["temporal_constraint_violated"]


# ---- fix 7 ------------------------------------------------------------------------------------------------------------------------------
def _run_dir(tmp_path, caller_events_in_stream):
    (tmp_path / "calls").mkdir(); (tmp_path / "live").mkdir()
    speech = [{"id": f"E{i}", "type": "customer_speech", "reference_text": f"turn {i}", "overlaps_with": ["A"] if i == 2 else []} for i in (1, 2, 3)]
    (tmp_path / "calls/P1.json").write_text(json.dumps({"plan": {"plan_id": "P1"}, "trace": {"events": speech}, "side": {}, "gates": {}, "meta": {}}))
    ev = [{"seq": 0, "type": "plan", "call_id": "P1", "role": "planner", "payload": {}, "ts": 1.0}] + \
         [{"seq": i + 1, "type": "caller_said", "call_id": "P1", "role": "caller", "payload": {"text": "x"}, "ts": 1.0} for i in range(caller_events_in_stream)]
    (tmp_path / "live/events.jsonl").write_text("".join(json.dumps(e) + "\n" for e in ev))
    return tmp_path


def _check(run):
    return next(c for c in COMPLETE.check(run)["checks"] if c["name"] == "caller_turns_reach_stream")


def test_fix7_missing_barge_in_caller_turn_fails_completeness(tmp_path):
    c = _check(_run_dir(tmp_path, 2))                     # GOLD-T5 002: 3 stored caller turns, 2 in the stream
    assert not c["ok"] and c["detail"]["calls"][0]["barge_in_turns"] == 1


def test_fix7_all_caller_turns_present_passes(tmp_path):
    assert _check(_run_dir(tmp_path, 3))["ok"]


def test_fix7_indic_fonts_are_inlined_not_external():
    from zen.live import fonts
    from zen.live.server import STATIC
    html = fonts.inject(STATIC.read_text(encoding="utf-8"))
    assert "data:font/woff2;base64," in html and 'font-family:"Noto Sans Tamil"' in html and fonts.PLACEHOLDER not in html
    assert "fonts.googleapis" not in html
    for f in ("src/zen/live/watch_page.py", "src/zen/live/meta_page.py"):
        s = (ROOT / f).read_text(); assert "font_css(" in s and "fonts.googleapis" not in s


def test_fix7_watch_page_inlines_only_used_scripts_and_stays_small(tmp_path):
    import json
    from zen.live.watch_page import render, render_static
    run = tmp_path / "r"; (run / "live").mkdir(parents=True)
    ev = [{"seq": 1, "call_id": "C1", "type": "plan", "role": "planner", "payload": {"archetype": "A", "language": "hi-IN"}}]
    ev += [{"seq": 2 + i, "call_id": "C1", "turn": i, "type": "agent_said" if i % 2 else "caller_said", "role": "agent",
            "payload": {"text": ("नमस्ते जी " if i % 2 else "வணக்கம் சார் ") * 20}} for i in range(1500)]
    (run / "live/events.jsonl").write_text("".join(json.dumps(e) + "\n" for e in ev))
    h = render(run)
    assert len(h.encode()) < 200_000
    assert 'font-family:"Noto Sans Devanagari";src:url(data:' in h and 'font-family:"Noto Sans Tamil";src:url(data:' in h
    assert 'font-family:"Noto Sans Telugu";src:url(data:' not in h and "__INDIC_FONTS__" not in h
    snap = render_static(run, "t")
    assert "overflow-x:clip" in snap and ":root[data-theme=dark] body" in snap


def test_fix7_barge_in_turn_is_emitted_and_badged():
    v3 = (ROOT / "src/zen/engine/v3.py").read_text(); viewer = (ROOT / "src/zen/live/static/viewer.html").read_text()
    assert "interrupted_agent_turn" in v3 and "emit_caller(utt, heard_" in v3 and "barge-in</span>" in viewer
