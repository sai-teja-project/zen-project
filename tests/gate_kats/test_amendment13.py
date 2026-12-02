"""Amendment 13 KATs (owner decisions 2026-11-30). (a) tenure-option/1 on stored GOLD-T2/GOLD-T3 traces; (c) stt-noise-gap/1 on stored
caller turns. Fixtures are the unedited copies in fp_t2/ and fp_t3/. Synthetic strings are used only for true positives the stored traces
do not contain."""
import json, sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src"))
K2 = Path(__file__).parent / "fp_t2"; K3 = Path(__file__).parent / "fp_t3"


@pytest.fixture(autouse=True)
def _gold(monkeypatch):
    monkeypatch.setenv("ZEN_V2", "1"); monkeypatch.setenv("ZEN_V3_GOLD", "1")


def _call(k, n): return json.loads((k / f"P2001-{n}.call.json").read_text())


def _errs(d):
    from zen.schemas.trace import Trace
    from zen.validation.validators import ValidationReport, check_tool_args_dialogue
    t = Trace.model_validate(d["trace"]); r = ValidationReport(trace_id=t.trace_id); check_tool_args_dialogue(t, r)
    return [e for e in r.errors if e.code == "tool_arg_unsupported" and "tenure" in e.message]


# ---- (a) tenure-option/1
def test_tenure_offered_for_stated_budget_is_allowed():
    assert _errs(_call(K2, "000")) == []          # GOLD-T2 000 E33: budget 25,000 stated at E32; E35 states "84 மாச tenure"


def test_tenure_without_budget_is_an_error():
    d = _call(K2, "000"); ev = d["trace"]["events"]
    cut = next(i for i, e in enumerate(ev) if e["id"] == "E32")       # drop the caller's budget turn (a slice; nothing edited)
    d["trace"]["events"] = [e for i, e in enumerate(ev) if i != cut]
    assert _errs(d)


def test_tenure_not_stated_to_the_caller_is_an_error():
    from zen.validation.validators import tenure_stated, caller_budget_stated
    assert caller_budget_stated(["31 aayiramaa? rompa athikam, 25,000-kkulla thaan mudiyum"])
    assert not tenure_stated("84", "SX(O)-லயே indicative EMI 24,210 வரும்")        # EMI given, tenure never said
    assert tenure_stated("72", "SX(O)-க்கே 72 அல்லது 84 months tenure-ல") and tenure_stated("84", "7 साल के लिए EMI")


def test_per_turn_option_allowed():
    """GOLD-T3 000 a9: 'Should I check the EMI for 84 months instead?' after the caller's 25,000 limit."""
    from zen.engine.v3_turn_gates import unreturned_issues
    d = _call(K3, "000"); ev = d["trace"]["events"]; a = next(x for x in d["side"]["turn_attempts"] if x["attempt_id"] == "P2001-000-a9")
    ag = [i for i, e in enumerate(ev) if e["type"] == "agent_generated"]; cut = ag[a["turn"]] if a["turn"] < len(ag) else len(ev)
    tids = {x["id"] for x in a["tool_events"]}
    pre = sorted([e for e in ev[:cut] if e["id"] not in tids] + a["tool_events"], key=lambda e: int(e["id"][1:]))
    out = unreturned_issues(pre + [{"id": "EX", "type": "agent_generated", "raw_text": a["text"]}], d["trace"]["initial_state"], d["trace"]["agent_system_prompt"])
    assert not [x for x in out if "84" in x]


# ---- (c) stt-noise-gap/1
def test_noise_marker_becomes_a_gap():
    from zen.simulation.stt_channel import noise_gap
    stored = [e["reference_text"] for n in ("001", "011") for e in _call(K3, n)["trace"]["events"]
              if e["type"] == "customer_speech" and "[noise]" in (e.get("reference_text") or "")]
    assert stored
    for t in stored:
        out, n = noise_gap(t)
        assert "[noise]" not in out and n >= 1 and out.strip()
    assert noise_gap("mera number rup- [noise] 4690 hai") == ("mera number 4690 hai", 2)
    assert noise_gap("SX-kku evlo?") == ("SX-kku evlo?", 0)        # a hyphen inside a word is not a cut
